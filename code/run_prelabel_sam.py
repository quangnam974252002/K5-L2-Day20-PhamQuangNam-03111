"""
Lab Ngay 20 - Task 2: Chay pre-label ket hop MobileSAM (cat polygon drivable)
va YOLOv8n (traffic_light, traffic_sign) tren clip 20 frame, xuat CVAT for video 1.1 (.xml).
"""
import sys
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
from PIL import Image, ImageDraw
from ultralytics import SAM, YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
FRAMES_DIR = BASE_DIR / "frames"
OUT_DIR = BASE_DIR / "prelabel"
CODE_DIR = BASE_DIR / "code"
TEAM_PREFIX = "teamA"

COCO_TO_ROAD = {9: "traffic_light", 11: "traffic_sign"}


def mask_to_polygon(mask_bool: np.ndarray, eps_ratio: float = 0.004):
    """Chuyen binary mask thanh 1 polygon gon nhe (<= ~45 dinh) de de sua trong CVAT."""
    mask_u8 = (mask_bool.astype(np.uint8)) * 255
    contours, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 2000:
        return None
    peri = cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, eps_ratio * peri, True)
    pts = [(float(p[0][0]), float(p[0][1])) for p in approx]
    return pts if len(pts) >= 3 else None


def run_sam_yolo(clip_id: str = "c09"):
    clip_dir = FRAMES_DIR / clip_id
    imgs = sorted(clip_dir.glob("*.jpg"))
    if not imgs:
        raise FileNotFoundError(f"Khong tim thay anh trong {clip_dir}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    sam_weights = CODE_DIR / "mobile_sam.pt"
    yolo_weights = CODE_DIR / "yolov8n.pt"
    sam_model = SAM(str(sam_weights) if sam_weights.exists() else "mobile_sam.pt")
    yolo_model = YOLO(str(yolo_weights) if yolo_weights.exists() else "yolov8n.pt")

    pos_neg_points = [[640, 575], [900, 540], [640, 100], [980, 695], [340, 650]]
    pos_neg_labels = [1, 1, 0, 0, 0]

    drivable_polys = {}
    yolo_tracks = {}
    next_fb = 1000

    for fidx, img_path in enumerate(imgs):
        s_res = sam_model.predict(
            str(img_path),
            points=pos_neg_points,
            labels=pos_neg_labels,
            verbose=False,
        )[0]
        if s_res.masks is not None and len(s_res.masks.data) > 0:
            best_mask = None
            best_area = 0
            for m in s_res.masks.data.cpu().numpy():
                area = float(m.sum())
                if area > best_area:
                    best_area = area
                    best_mask = m > 0.5
            if best_mask is not None:
                poly = mask_to_polygon(best_mask)
                if poly:
                    drivable_polys[fidx] = poly

        y_res = yolo_model.track(
            str(img_path),
            persist=True,
            conf=0.15,
            classes=list(COCO_TO_ROAD.keys()),
            verbose=False,
        )[0]
        if y_res.boxes is not None and len(y_res.boxes) > 0:
            xyxy = y_res.boxes.xyxy.cpu().numpy()
            cls_ids = y_res.boxes.cls.cpu().numpy().astype(int)
            confs = y_res.boxes.conf.cpu().numpy()
            ids = y_res.boxes.id.cpu().numpy().astype(int) if y_res.boxes.id is not None else None
            for i in range(len(cls_ids)):
                lbl = COCO_TO_ROAD.get(int(cls_ids[i]))
                if not lbl:
                    continue
                tid = int(ids[i]) if ids is not None else next_fb
                if ids is None:
                    next_fb += 1
                x1, y1, x2, y2 = [float(v) for v in xyxy[i]]
                yolo_tracks.setdefault(tid, {"label": lbl, "boxes": []})["boxes"].append(
                    (fidx, x1, y1, x2, y2, float(confs[i]))
                )

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = f"{TEAM_PREFIX}_{clip_id}"
    ET.SubElement(task, "size").text = str(len(imgs))
    ET.SubElement(task, "mode").text = "interpolation"

    track_idx = 0
    if drivable_polys:
        tr = ET.SubElement(root, "track", id=str(track_idx), label="drivable", source="auto")
        track_idx += 1
        for fidx, pts in sorted(drivable_polys.items()):
            pts_str = ";".join(f"{x:.2f},{y:.2f}" for x, y in pts)
            p_el = ET.SubElement(
                tr, "polygon",
                frame=str(fidx), outside="0", occluded="0", keyframe="1",
                points=pts_str, z_order="0",
            )
            ET.SubElement(p_el, "attribute", name="area_type").text = "direct"

    for _, tdata in sorted(yolo_tracks.items()):
        lbl = tdata["label"]
        boxes = sorted(tdata["boxes"], key=lambda x: x[0])
        tr = ET.SubElement(root, "track", id=str(track_idx), label=lbl, source="auto")
        track_idx += 1
        for (fidx, x1, y1, x2, y2, _) in boxes:
            b_el = ET.SubElement(
                tr, "box",
                frame=str(fidx), outside="0", occluded="0", keyframe="1",
                xtl=f"{x1:.2f}", ytl=f"{y1:.2f}", xbr=f"{x2:.2f}", ybr=f"{y2:.2f}", z_order="0",
            )
            if lbl == "traffic_light":
                ET.SubElement(b_el, "attribute", name="color").text = "unknown"
                ET.SubElement(b_el, "attribute", name="type").text = "vehicle"
                ET.SubElement(b_el, "attribute", name="facing").text = "front"
            else:
                ET.SubElement(b_el, "attribute", name="group").text = "prohibitory"
                ET.SubElement(b_el, "attribute", name="facing").text = "front"
        last_f, x1, y1, x2, y2, _ = boxes[-1]
        if last_f + 1 < len(imgs):
            b_el = ET.SubElement(
                tr, "box",
                frame=str(last_f + 1), outside="1", occluded="0", keyframe="1",
                xtl=f"{x1:.2f}", ytl=f"{y1:.2f}", xbr=f"{x2:.2f}", ybr=f"{y2:.2f}", z_order="0",
            )
            if lbl == "traffic_light":
                ET.SubElement(b_el, "attribute", name="color").text = "unknown"
                ET.SubElement(b_el, "attribute", name="type").text = "vehicle"
                ET.SubElement(b_el, "attribute", name="facing").text = "front"
            else:
                ET.SubElement(b_el, "attribute", name="group").text = "prohibitory"
                ET.SubElement(b_el, "attribute", name="facing").text = "front"

    xml_str = minidom.parseString(ET.tostring(root, encoding="utf-8")).toprettyxml(indent="  ")
    xml_path = OUT_DIR / f"{TEAM_PREFIX}_{clip_id}_prelabel_sam.xml"
    xml_path.write_text(xml_str, encoding="utf-8")

    sample_idxs = [0, 6, 13, 19]
    tw, th = 640, 360
    sheet = Image.new("RGB", (2 * tw, 2 * th), (20, 20, 20))
    for k, fidx in enumerate(sample_idxs):
        with Image.open(imgs[fidx]).convert("RGBA") as im:
            overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            odraw = ImageDraw.Draw(overlay)
            if fidx in drivable_polys:
                pts = drivable_polys[fidx]
                odraw.polygon(pts, fill=(0, 220, 100, 90), outline=(0, 255, 120, 255))
            im = Image.alpha_composite(im, overlay).convert("RGB")
            draw = ImageDraw.Draw(im)
            draw.rectangle([0, 0, 240, 26], fill=(0, 0, 0))
            n_pts = len(drivable_polys.get(fidx, []))
            draw.text((6, 5), f"{clip_id} frame {fidx:02d} | drivable ({n_pts} pts)", fill=(0, 255, 120))
            im_r = im.resize((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(k, 2)
            sheet.paste(im_r, (c * tw, r * th))
    preview_path = OUT_DIR / f"{clip_id}_sam_preview.jpg"
    sheet.save(preview_path, quality=88)

    avg_pts = sum(len(v) for v in drivable_polys.values()) / max(1, len(drivable_polys))
    print(f"=== MobileSAM + YOLO PRE-LABEL ({clip_id}) ===")
    print(f"drivable polygons: {len(drivable_polys)}/20 frames (avg {avg_pts:.1f} vertices/frame)")
    print(f"YOLO tracks:       {len(yolo_tracks)}")
    print(f"XML CVAT 1.1:      {xml_path}")
    print(f"Preview:           {preview_path}")


if __name__ == "__main__":
    cid = sys.argv[1] if len(sys.argv) > 1 else "c09"
    run_sam_yolo(cid)
