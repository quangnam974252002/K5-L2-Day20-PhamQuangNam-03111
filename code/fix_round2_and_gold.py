"""
Lab Ngay 20 - Task 6 (Round 2):
Ap dung cac sua doi tu Guideline v1 (CR-T009-01..03) len file XML CVAT for video 1.1:
  1) c01: tao teamA_c01_TV1_v1.xml, teamA_c01_TV2_v1.xml, va teamA_c01_team_gold.xml
  2) c05: gop cac shape 1-frame cua TV3 thanh track lien tuc (teamA_c05_TV3_v1.xml)
          va chot teamA_c05_team_gold.xml tu ban 5-track chuan (c05.zip)
  3) c07: gop 9 track road_curb 1-frame (f4..f12) thanh 1 track lien tuc (fix QCV-21)
"""
import copy
import shutil
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
import evaluate_iaa_qc as ev

BASE_DIR = Path(__file__).resolve().parent.parent
EXP_DIR = BASE_DIR / "cvat_export"


def write_pretty_xml(root: ET.Element, out_path: Path):
    raw = ET.tostring(root, encoding="utf-8")
    parsed = minidom.parseString(raw)
    pretty = "\n".join(line for line in parsed.toprettyxml(indent="  ").splitlines() if line.strip())
    out_path.write_text(pretty + "\n", encoding="utf-8")


def fix_c01_round2():
    # 1) TV1_v1: sua traffic_sign.group (other -> prohibitory/supplementary theo CR-T009-02)
    #    va bo 2 track alternative f15..19 theo CR-T009-03
    t1 = ET.parse(EXP_DIR / "teamA_c01_TV1.xml")
    r1 = t1.getroot()
    # Xem track 3 va 4 la bien nao dua tren toa do ytl (bien chinh nam tren, bien phu nam duoi)
    sign_tracks = [tr for tr in r1.findall("track") if tr.attrib["label"] == "traffic_sign"]
    if len(sign_tracks) == 2:
        def avg_ytl(tr):
            bs = [float(b.attrib["ytl"]) for b in tr.findall("box") if b.attrib.get("outside", "0") != "1"]
            return sum(bs) / len(bs) if bs else 0.0
        sign_tracks.sort(key=avg_ytl)
        # Bien tren = prohibitory (cam re trai), bien duoi = supplementary (bien phu o to)
        for tr, grp in zip(sign_tracks, ["prohibitory", "supplementary"]):
            for b in tr.findall("box"):
                for a in b.findall("attribute"):
                    if a.attrib["name"] == "group":
                        a.text = grp

    # Bo track drivable alternative (CR-T009-03 cho duong hep c01)
    for tr in list(r1.findall("track")):
        if tr.attrib["label"] == "drivable":
            first_p = tr.find("polygon")
            if first_p is not None:
                is_alt = any(
                    a.attrib["name"] == "area_type" and (a.text or "").strip() == "alternative"
                    for a in first_p.findall("attribute")
                )
                if is_alt:
                    r1.remove(tr)

    # Re-index track ids
    for idx, tr in enumerate(r1.findall("track")):
        tr.attrib["id"] = str(idx)
    write_pretty_xml(r1, EXP_DIR / "teamA_c01_TV1_v1.xml")

    # 2) TV2_v1: sua lane track 2 (white solid ben phai) position L1 -> R1 theo CR-T009-01
    t2 = ET.parse(EXP_DIR / "teamA_c01_TV2.xml")
    r2 = t2.getroot()
    for tr in r2.findall("track"):
        if tr.attrib["label"] == "lane":
            first_pl = tr.find("polyline")
            if first_pl is not None:
                is_white = any(
                    a.attrib["name"] == "color" and (a.text or "").strip() == "white"
                    for a in first_pl.findall("attribute")
                )
                if is_white:
                    for pl in tr.findall("polyline"):
                        for a in pl.findall("attribute"):
                            if a.attrib["name"] == "position":
                                a.text = "R1"
    write_pretty_xml(r2, EXP_DIR / "teamA_c01_TV2_v1.xml")

    # 3) teamA_c01_team_gold.xml: ban chuan nhat quan theo Guideline v1
    #    (du 7 track: drivable direct, lane L1 yellow dashed, lane R1 white solid,
    #     road_curb, traffic_light, traffic_sign prohibitory & supplementary)
    shutil.copy2(EXP_DIR / "teamA_c01_TV2_v1.xml", EXP_DIR / "teamA_c01_team_gold.xml")


def link_fragmented_tracks(in_xml: Path, out_xml: Path, max_poly_dist: float = 80.0, min_iou: float = 0.2):
    """Gop cac track 1-frame roi rac (do ve Shape le) thanh Track lien tuc theo IoU/khoang cach."""
    tree = ET.parse(in_xml)
    root = tree.getroot()
    frames_map, _ = ev.parse_cvat_video_xml(in_xml)

    # Thu thap element goc theo (track_id, frame)
    orig_el = {}
    for tr in root.findall("track"):
        tid = tr.attrib["id"]
        for ch in tr:
            if ch.tag in ("box", "polygon", "polyline") and ch.attrib.get("outside", "0") != "1":
                orig_el[(tid, int(ch.attrib["frame"]))] = copy.deepcopy(ch)

    # Noi cac frame lien tiep thanh track lien tuc
    active_tracks = []  # [{"label", "type", "last_frame", "last_item", "elements": [(frame, el)]}]
    for fidx in sorted(frames_map.keys()):
        used_tracks = set()
        for item in frames_map[fidx]:
            best_ti = None
            best_sc = 0.0
            for ti, tr in enumerate(active_tracks):
                if ti in used_tracks:
                    continue
                if tr["label"] != item["label"] or tr["type"] != item["type"]:
                    continue
                if fidx - tr["last_frame"] > 2:
                    continue
                if item["type"] == "polyline":
                    d = ev.polyline_mean_dist(item["pts"], tr["last_item"]["pts"])
                    sc = 1.0 / (1.0 + d) if d <= max_poly_dist else 0.0
                else:
                    sc = ev.bbox_iou(item["bbox"], tr["last_item"]["bbox"])
                    if sc < min_iou:
                        sc = 0.0
                if sc > best_sc:
                    best_sc = sc
                    best_ti = ti

            el_copy = orig_el[(item["track_id"], fidx)]
            if best_ti is not None:
                active_tracks[best_ti]["last_frame"] = fidx
                active_tracks[best_ti]["last_item"] = item
                active_tracks[best_ti]["elements"].append((fidx, el_copy))
                used_tracks.add(best_ti)
            else:
                active_tracks.append({
                    "label": item["label"],
                    "type": item["type"],
                    "last_frame": fidx,
                    "last_item": item,
                    "elements": [(fidx, el_copy)],
                })

    # Rebuild XML tracks
    for tr in list(root.findall("track")):
        root.remove(tr)

    for new_id, tr in enumerate(active_tracks):
        tr_el = ET.SubElement(root, "track", id=str(new_id), label=tr["label"], source="manual")
        for fidx, el in sorted(tr["elements"], key=lambda x: x[0]):
            el.attrib["outside"] = "0"
            el.attrib["keyframe"] = "1"
            tr_el.append(el)
        # Add outside=1 closing frame if track ends before frame 19
        last_f, last_el = tr["elements"][-1]
        if last_f < 19:
            close_el = copy.deepcopy(last_el)
            close_el.attrib["frame"] = str(last_f + 1)
            close_el.attrib["outside"] = "1"
            close_el.attrib["keyframe"] = "1"
            tr_el.append(close_el)

    write_pretty_xml(root, out_xml)
    return len(active_tracks)


def main():
    fix_c01_round2()
    print("[c01] Da tao: teamA_c01_TV1_v1.xml, teamA_c01_TV2_v1.xml, teamA_c01_team_gold.xml")

    n_c05 = link_fragmented_tracks(EXP_DIR / "teamA_c05_TV3.xml", EXP_DIR / "teamA_c05_TV3_v1.xml")
    shutil.copy2(EXP_DIR / "teamA_c05_extra.xml", EXP_DIR / "teamA_c05_team_gold.xml")
    print(f"[c05] Da gop TV3 tu 158 track -> {n_c05} track (teamA_c05_TV3_v1.xml) & chot teamA_c05_team_gold.xml")

    n_c07 = link_fragmented_tracks(EXP_DIR / "teamA_c07_TV3.xml", EXP_DIR / "teamA_c07_TV3.xml")
    print(f"[c07] Da gop 9 road_curb 1-frame -> tong con {n_c07} track lien tuc (fix QCV-21)")


if __name__ == "__main__":
    main()
