"""
Lab Ngay 20 - Script tai doan video tu sources.csv, cat 20 frame (5 fps, 1280px),
tao contact sheet va kiem tra quy cach QCD-25 / QCD-27.
"""
import csv
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES_CSV = BASE_DIR / "sources.csv"
RAW_DIR = BASE_DIR / "raw"
FRAMES_DIR = BASE_DIR / "frames"
SHEETS_DIR = BASE_DIR / "contact_sheets"
TEAM_PREFIX = "teamA"  # Doi thanh ten nhom cua ban neu can

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


def hms_to_seconds(hms: str) -> int:
    parts = [int(x) for x in hms.strip().split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def seconds_to_hms(sec: int) -> str:
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def extract_url(url_or_owner: str) -> str:
    m = re.search(r"https?://\S+", url_or_owner)
    return m.group(0).rstrip(")") if m else ""


def download_section(url: str, start_hms: str, out_path: Path):
    start_sec = max(0, hms_to_seconds(start_hms) - 2)
    end_sec = start_sec + 10
    section = f"*{seconds_to_hms(start_sec)}-{seconds_to_hms(end_sec)}"
    if out_path.exists():
        out_path.unlink()
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-f", "bv*[height<=1080][ext=mp4]/bv*[height<=1080]/best[height<=1080]",
        "--download-sections", section,
        "--force-keyframes-at-cuts",
        "--ffmpeg-location", str(Path(FFMPEG_EXE).parent),
        "--no-playlist",
        "-o", str(out_path),
        url,
    ]
    # yt-dlp needs ffmpeg named 'ffmpeg.exe' in ffmpeg-location or direct path
    cmd[cmd.index("--ffmpeg-location") + 1] = FFMPEG_EXE
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"yt-dlp failed for {url}:\n{res.stderr[-500:]}")


def cut_20_frames(video_path: Path, clip_id: str) -> Path:
    out_dir = FRAMES_DIR / clip_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    out_pattern = str(out_dir / f"{TEAM_PREFIX}_{clip_id}_%03d.jpg")
    cmd = [
        FFMPEG_EXE, "-y",
        "-ss", "00:00:02",
        "-i", str(video_path),
        "-vf", "fps=5,scale=1280:-2",
        "-frames:v", "20",
        "-q:v", "2",
        out_pattern,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {clip_id}:\n{res.stderr[-500:]}")
    return out_dir


def make_clip_contact_sheet(clip_id: str, out_dir: Path) -> Path:
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    imgs = sorted(out_dir.glob("*.jpg"))
    thumb_w, thumb_h = 320, 180
    cols, rows = 5, 4
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(imgs[:20]):
        with Image.open(p) as im:
            im_r = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            r, c = divmod(idx, cols)
            sheet.paste(im_r, (c * thumb_w, r * thumb_h))
            draw.rectangle([c * thumb_w, r * thumb_h, c * thumb_w + 95, r * thumb_h + 18], fill=(0, 0, 0))
            draw.text((c * thumb_w + 4, r * thumb_h + 3), f"{clip_id} #{idx+1:02d}", fill=(255, 255, 0))
    sheet_path = SHEETS_DIR / f"contact_{clip_id}.jpg"
    sheet.save(sheet_path, quality=85)
    return sheet_path


def make_master_contact_sheet(clip_ids):
    """Ghep 4 frame dai dien (001, 007, 014, 020) cua moi clip thanh 1 anh tong."""
    thumb_w, thumb_h = 320, 180
    sample_idxs = [0, 6, 13, 19]
    sheet = Image.new("RGB", (len(sample_idxs) * thumb_w, len(clip_ids) * thumb_h), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for r, cid in enumerate(clip_ids):
        imgs = sorted((FRAMES_DIR / cid).glob("*.jpg"))
        for c, idx in enumerate(sample_idxs):
            if idx < len(imgs):
                with Image.open(imgs[idx]) as im:
                    im_r = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
                    sheet.paste(im_r, (c * thumb_w, r * thumb_h))
                    draw.rectangle([c * thumb_w, r * thumb_h, c * thumb_w + 130, r * thumb_h + 18], fill=(0, 0, 0))
                    draw.text((c * thumb_w + 4, r * thumb_h + 3), f"{cid} - f{idx+1:03d}", fill=(255, 255, 0))
    master_path = BASE_DIR / "contact_sheet.jpg"
    sheet.save(master_path, quality=85)
    return master_path


def verify_dataset(rows):
    print("\n=== KIEM TRA QUY CACH (QCD-25 & QCD-27) ===")
    all_ok = True
    for row in rows:
        cid = row["clip_id"]
        cdir = FRAMES_DIR / cid
        imgs = sorted(cdir.glob("*.jpg"))
        hashes = set()
        widths = set()
        for p in imgs:
            hashes.add(hashlib.md5(p.read_bytes()).hexdigest())
            with Image.open(p) as im:
                widths.add(im.width)
        ok_count = len(imgs) == 20
        ok_width = widths == {1280}
        ok_dup = len(hashes) == len(imgs)
        ok_src = bool(row["url_or_owner"].strip() and row["licence_or_consent"].strip())
        status = "OK" if (ok_count and ok_width and ok_dup and ok_src) else "FAIL"
        if status != "OK":
            all_ok = False
        print(f"  {cid}: {status} | frames={len(imgs)} | widths={widths} | unique={len(hashes)}/20 | scene={row['scene']} ({row['conditions']})")
    print("KET QUA TONG:", "DAT CHUAN 100%" if all_ok else "CO LOI CAN XEM LAI")


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    with open(SOURCES_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    processed = []
    for row in rows:
        cid = row["clip_id"]
        vfile = RAW_DIR / row["video_file"]
        url = extract_url(row["url_or_owner"])
        start_time = row["start_time"]
        print(f"\n[{cid}] Dang tai doan 10s tu {url} (start={start_time})...")
        try:
            download_section(url, start_time, vfile)
            out_dir = cut_20_frames(vfile, cid)
            make_clip_contact_sheet(cid, out_dir)
            n = len(list(out_dir.glob("*.jpg")))
            print(f"[{cid}] XONG -> {out_dir} ({n} frames)")
            processed.append(cid)
        except Exception as e:
            print(f"[{cid}] LOI: {e}")

    if processed:
        master = make_master_contact_sheet(processed)
        print(f"\nDa tao contact sheet tong: {master}")
    verify_dataset(rows)


if __name__ == "__main__":
    main()
