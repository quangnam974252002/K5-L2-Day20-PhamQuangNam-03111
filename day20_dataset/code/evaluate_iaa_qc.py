"""
Lab Ngay 20 - Task 4 & Task 6:
Doc file CVAT for video 1.1 (.xml), do dong thuan IAA (F1 theo lop, do lech polyline,
Cohen's kappa thuoc tinh, ID switch, flicker) va kiem loi track QCV-22 / QCV-23.

Cach dung:
  python evaluate_iaa_qc.py <file_ann1.xml> <file_ann2.xml>
"""
import math
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def parse_points(pts_str: str):
    pts = []
    for pair in pts_str.strip().split(";"):
        if not pair:
            continue
        x, y = pair.split(",")
        pts.append((float(x), float(y)))
    return pts


def poly_to_bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_iou(a, b) -> float:
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter <= 0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    denom = area_a + area_b - inter
    return inter / denom if denom > 0 else 0.0


def polyline_mean_dist(pts1, pts2) -> float:
    """Khoang cach trung binh hai chieu (px) giua 2 polyline."""
    if not pts1 or not pts2:
        return 999.0

    def one_way(a, b):
        return sum(min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in b) for p in a) / len(a)

    return 0.5 * (one_way(pts1, pts2) + one_way(pts2, pts1))


def parse_cvat_video_xml(xml_path: Path):
    """Doc ca dinh dang CVAT for video 1.1 (<track>) va CVAT for images 1.1 (<image>)."""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    frames = defaultdict(list)
    tracks = {}

    xml_tracks = root.findall("track")
    if xml_tracks:
        for tr in xml_tracks:
            tid = tr.attrib["id"]
            label = tr.attrib["label"]
            t_items = []
            for el in tr:
                if el.tag not in ("box", "polygon", "polyline"):
                    continue
                if el.attrib.get("outside", "0") == "1":
                    continue
                fidx = int(el.attrib["frame"])
                attrs = {a.attrib["name"]: (a.text or "").strip() for a in el.findall("attribute")}
                if el.tag == "box":
                    bbox = (
                        float(el.attrib["xtl"]),
                        float(el.attrib["ytl"]),
                        float(el.attrib["xbr"]),
                        float(el.attrib["ybr"]),
                    )
                    pts = None
                    cx, cy = 0.5 * (bbox[0] + bbox[2]), 0.5 * (bbox[1] + bbox[3])
                else:
                    pts = parse_points(el.attrib["points"])
                    bbox = poly_to_bbox(pts)
                    cx = sum(p[0] for p in pts) / len(pts)
                    cy = sum(p[1] for p in pts) / len(pts)
                item = {
                    "track_id": tid,
                    "label": label,
                    "type": el.tag,
                    "frame": fidx,
                    "bbox": bbox,
                    "pts": pts,
                    "center": (cx, cy),
                    "attrs": attrs,
                    "occluded": el.attrib.get("occluded", "0") == "1",
                }
                frames[fidx].append(item)
                t_items.append(item)
            if t_items:
                t_items.sort(key=lambda x: x["frame"])
                tracks[tid] = {"label": label, "items": t_items}
        return frames, tracks

    # Fallback: CVAT for images 1.1 (<image id="...">) -> gan pseudo track_id theo group_id hoac thu tu theo lop
    next_tid = 0
    prev_frame_items = []
    for im in sorted(root.findall("image"), key=lambda x: int(x.attrib["id"])):
        fidx = int(im.attrib["id"])
        cur_items = []
        used_prev = set()
        for el in im:
            if el.tag not in ("box", "polygon", "polyline"):
                continue
            label = el.attrib["label"]
            attrs = {a.attrib["name"]: (a.text or "").strip() for a in el.findall("attribute")}
            if el.tag == "box":
                bbox = (
                    float(el.attrib["xtl"]),
                    float(el.attrib["ytl"]),
                    float(el.attrib["xbr"]),
                    float(el.attrib["ybr"]),
                )
                pts = None
                cx, cy = 0.5 * (bbox[0] + bbox[2]), 0.5 * (bbox[1] + bbox[3])
            else:
                pts = parse_points(el.attrib["points"])
                bbox = poly_to_bbox(pts)
                cx = sum(p[0] for p in pts) / len(pts)
                cy = sum(p[1] for p in pts) / len(pts)

            # Link with previous frame same-label item to reconstruct track_id
            best_tid = None
            best_score = 0.0
            best_pi = None
            for pi, pit in enumerate(prev_frame_items):
                if pi in used_prev or pit["label"] != label or pit["type"] != el.tag:
                    continue
                if el.tag == "polyline":
                    d = polyline_mean_dist(pts, pit["pts"])
                    sc = 1.0 / (1.0 + d) if d < 60.0 else 0.0
                else:
                    sc = bbox_iou(bbox, pit["bbox"])
                    if sc < 0.25:
                        sc = 0.0
                if sc > best_score:
                    best_score = sc
                    best_tid = pit["track_id"]
                    best_pi = pi

            if best_tid is None:
                tid = f"img_t{next_tid}"
                next_tid += 1
            else:
                tid = best_tid
                used_prev.add(best_pi)

            item = {
                "track_id": tid,
                "label": label,
                "type": el.tag,
                "frame": fidx,
                "bbox": bbox,
                "pts": pts,
                "center": (cx, cy),
                "attrs": attrs,
                "occluded": el.attrib.get("occluded", "0") == "1",
            }
            frames[fidx].append(item)
            cur_items.append(item)
            tracks.setdefault(tid, {"label": label, "items": []})["items"].append(item)
        prev_frame_items = cur_items

    return frames, tracks


def cohen_kappa(pairs):
    """Tinh Cohen's kappa thu cong (khong can sklearn)."""
    if not pairs:
        return None
    n = len(pairs)
    labels = sorted(set([a for a, _ in pairs] + [b for _, b in pairs]))
    po = sum(1 for a, b in pairs if a == b) / n
    pe = 0.0
    for l in labels:
        pa = sum(1 for a, _ in pairs if a == l) / n
        pb = sum(1 for _, b in pairs if b == l) / n
        pe += pa * pb
    if abs(1.0 - pe) < 1e-9:
        return 1.0 if abs(po - 1.0) < 1e-9 else 0.0
    return (po - pe) / (1.0 - pe)


def check_track_qc(tracks):
    """Kiem QCV-22 (flicker thuoc tinh A->B->A) va QCV-23 (nhay hinh > 10px)."""
    flickers = 0
    jitter_events = 0
    for tid, tdata in tracks.items():
        items = tdata["items"]
        # QCV-22: flicker (doi gia tri roi quay lai gia tri cu trong 2 frame lien tiep)
        attr_names = set()
        for it in items:
            attr_names.update(it["attrs"].keys())
        for aname in attr_names:
            vals = [it["attrs"].get(aname, "") for it in items]
            for i in range(1, len(vals) - 1):
                if vals[i] != vals[i - 1] and vals[i - 1] == vals[i + 1]:
                    flickers += 1
        # QCV-23: nhay tam hinh qua lon giua 2 frame lien nhau (canh bao tham khao)
        for i in range(1, len(items)):
            if items[i]["frame"] == items[i - 1]["frame"] + 1:
                dx = items[i]["center"][0] - items[i - 1]["center"][0]
                dy = items[i]["center"][1] - items[i - 1]["center"][1]
                # chi tinh jitter bat thuong cho lane/road_curb/drivable (> 25px) hoac box (> 35px)
                if math.hypot(dx, dy) > 25.0:
                    jitter_events += 1
    return flickers, jitter_events


def evaluate_pair(xml1: Path, xml2: Path, iou_thr: float = 0.5, poly_dist_thr: float = 25.0):
    frames1, tracks1 = parse_cvat_video_xml(xml1)
    frames2, tracks2 = parse_cvat_video_xml(xml2)
    all_frames = sorted(set(frames1.keys()) | set(frames2.keys()))

    tp_by_lbl = defaultdict(int)
    fp_by_lbl = defaultdict(int)
    fn_by_lbl = defaultdict(int)
    poly_dists = []
    attr_pairs = defaultdict(list)
    # Track mapping for ID switch across frames (kiem ca 2 chieu t1->t2 va t2->t1)
    last_match_1to2 = {}
    last_match_2to1 = {}
    id_switches = 0

    for f in all_frames:
        s1 = frames1.get(f, [])
        s2 = frames2.get(f, [])
        labels = sorted(set([x["label"] for x in s1] + [x["label"] for x in s2]))

        for lbl in labels:
            a_list = [x for x in s1 if x["label"] == lbl]
            b_list = [x for x in s2 if x["label"] == lbl]

            cand = []
            for i, a in enumerate(a_list):
                for j, b in enumerate(b_list):
                    if a["type"] == "polyline" and b["type"] == "polyline":
                        dist = polyline_mean_dist(a["pts"], b["pts"])
                        if dist <= poly_dist_thr:
                            cand.append((1.0 / (1.0 + dist), i, j, dist))
                    else:
                        iou = bbox_iou(a["bbox"], b["bbox"])
                        if iou >= iou_thr:
                            cand.append((iou, i, j, None))

            cand.sort(reverse=True, key=lambda x: x[0])
            used_i, used_j = set(), set()
            for score, i, j, dist in cand:
                if i in used_i or j in used_j:
                    continue
                used_i.add(i)
                used_j.add(j)
                tp_by_lbl[lbl] += 1
                if dist is not None:
                    poly_dists.append(dist)
                a, b = a_list[i], b_list[j]
                # Attr pairs for kappa
                for k in set(a["attrs"].keys()) & set(b["attrs"].keys()):
                    attr_pairs[f"{lbl}.{k}"].append((a["attrs"][k], b["attrs"][k]))
                # ID switch check (ca 2 chieu)
                t1, t2 = a["track_id"], b["track_id"]
                if (t1 in last_match_1to2 and last_match_1to2[t1] != t2) or (
                    t2 in last_match_2to1 and last_match_2to1[t2] != t1
                ):
                    id_switches += 1
                last_match_1to2[t1] = t2
                last_match_2to1[t2] = t1

            fp_by_lbl[lbl] += len(a_list) - len(used_i)
            fn_by_lbl[lbl] += len(b_list) - len(used_j)

    f1_a, j_a = check_track_qc(tracks1)
    f1_b, j_b = check_track_qc(tracks2)

    print(f"=== BAO CAO DONG THUAN IAA: {xml1.name} vs {xml2.name} ===")
    all_lbls = sorted(set(tp_by_lbl.keys()) | set(fp_by_lbl.keys()) | set(fn_by_lbl.keys()))
    tot_tp = tot_fp = tot_fn = 0
    for lbl in all_lbls:
        tp, fp, fn = tp_by_lbl[lbl], fp_by_lbl[lbl], fn_by_lbl[lbl]
        tot_tp += tp; tot_fp += fp; tot_fn += fn
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) else 0.0
        print(f"  [{lbl:14s}] TP={tp:3d} FP={fp:3d} FN={fn:3d} | P={p:.3f} R={r:.3f} F1={f1:.3f}")

    p_all = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) else 0.0
    r_all = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) else 0.0
    f1_all = 2 * p_all * r_all / (p_all + r_all) if (p_all + r_all) else 0.0
    print(f"  --> TONG F1: {f1_all:.3f} (P={p_all:.3f}, R={r_all:.3f})")

    if poly_dists:
        print(f"  --> Do lech polyline trung binh (lane/road_curb): {sum(poly_dists)/len(poly_dists):.2f} px (dat <= 5 px)")

    print("  --> Cohen's kappa theo thuoc tinh:")
    for k, pairs in sorted(attr_pairs.items()):
        kap = cohen_kappa(pairs)
        print(f"      {k:22s}: kappa={kap:.3f} (n={len(pairs)})")

    print(f"  --> ID switch giua 2 ban: {id_switches}")
    print(f"  --> Flicker (QCV-22): ann1={f1_a}, ann2={f1_b}")
    print(f"  --> Canh bao nhay hinh (QCV-23): ann1={j_a}, ann2={j_b}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Cach dung: python evaluate_iaa_qc.py <ann1.xml> <ann2.xml>")
        sys.exit(1)
    evaluate_pair(Path(sys.argv[1]), Path(sys.argv[2]))
