# Báo cáo đo đồng thuận (IAA Report) · Nhóm T009 · Lab Ngày 20

- **Script tính toán:** `code/evaluate_iaa_qc.py` · **Script sửa Round 2 & chốt team-gold:** `code/fix_round2_and_gold.py`
- **Định dạng dữ liệu:** 100% file trong `cvat_export/` chuẩn **`CVAT for video 1.1`** (`<track>`).
- **2 Overlap clip (40 frame):**
  - `c01` (Quận 4 TP.HCM · hẻm/đường nhỏ, vạch mờ, biển cấm & đèn): **TV1 vs TV2** (`teamA_c01_TV1.xml`, `teamA_c01_TV2.xml` → v1: `teamA_c01_TV1_v1.xml`, `teamA_c01_TV2_v1.xml` · chuẩn: `teamA_c01_team_gold.xml`)
  - `c05` (Đà Nẵng · giao lộ, vạch đứt, bó vỉa & xe máy): **TV3 vs TV4** (`teamA_c05_TV3.xml`, `teamA_c05_TV4.xml` → v1: `teamA_c05_TV3_v1.xml`, `teamA_c05_TV4.xml` · chuẩn: `teamA_c05_team_gold.xml`)

---

## 1. Đồng thuận Round 1 (v0)

### 1.1. Clip `c01` (TV1 vs TV2)
* **Tổng F1 = `0.878`** (TP=108, FP=10, FN=20, P=0.915, R=0.844):
  * `drivable`: F1 = `0.800` (TP=20, FP=10 do TV1 vẽ thêm 2 track `alternative` f15–f19).
  * `lane`: F1 = `1.000` (40/40), độ lệch polyline = **`9.74 px`**, `lane.position` kappa = **`0.000`** (TV2 để mặc định `L1` cho vạch trắng bên phải).
  * `road_curb`: F1 = **`0.000`** (TV2 gán 20 frame, TV1 không gán).
  * `traffic_light`: F1 = `1.000` (20/20), mọi thuộc tính kappa = `1.000`.
  * `traffic_sign`: F1 = `1.000` (28/28), nhưng `traffic_sign.group` kappa = **`0.000`** (TV1 để mặc định `other`, TV2 gán `prohibitory` + `supplementary`).
* **ID switch:** `0` · **Flicker (QCV-22):** TV1 = `0`, TV2 = `0`.

### 1.2. Clip `c05` (TV3 vs TV4)
* **Tổng F1 = `0.225`** (TP=20, FP=138, FN=0, P=0.127, R=1.000):
  * `drivable`: F1 = `0.488` (TV3 vẽ 62 polygon, TV4 vẽ 20 polygon `direct`).
  * `lane` & `road_curb`: F1 = **`0.000`** (TV4 bỏ sót hoàn toàn `lane` và `road_curb`).
* **ID switch:** **`19`** *(TV3 vẽ bằng Shape lẻ từng frame: 158 track / 158 hình, vi phạm QCV-21)* · **Flicker (QCV-22):** `0`.

---

## 2. Ba chỗ đồng thuận thấp nhất (xử lý ở Task 5 → Guideline v1)

1. **`road_curb` & `lane` (`F1 = 0.000`) + lỗi Shape lẻ (`19 ID switch` trên `c05`):** Xử lý bằng **`CR-T009-01`** (chốt tiêu chí `road_curb` ≥ 5 cm, bắt buộc đổi `L1`/`R1`, bắt buộc dùng chế độ Track).
2. **`traffic_sign.group` (`kappa = 0.000`) & `lane.position` (`kappa = 0.000`) trên `c01`:** Xử lý bằng **`CR-T009-02`** (thêm bảng tra nhanh QCVN 41, cấm để mặc định `other`).
3. **`drivable` (`direct` vs `alternative`, `F1 = 0.800` ở `c01`, `0.488` ở `c05`):** Xử lý bằng **`CR-T009-03`** (đường hẹp/hẻm chỉ vẽ 1 track `direct`, quy định ngưỡng `occluded`).

---

## 3. Đồng thuận Round 2 (v1) & So sánh v0 → v1

Sau khi áp dụng Guideline v1 (`CR-T009-01..03`) và gộp các track 1-frame của TV3 trên `c05` (158 track → 32 track liên tục):

| Chỉ số | `c01` (v0) | `c01` (v1) | `c05` (v0) | `c05` (v1) | Ghi chú thay đổi |
|---|---:|---:|---:|---:|---|
| **Tổng F1 (2 annotator)** | 0.878 | **0.915** | 0.225 | **0.225** | `c01` tăng +0.037 (`drivable` lên `1.000`); `c05` chờ TV4 bổ sung `lane`/`road_curb` |
| **F1 vs `team-gold`** | — | **0.915** *(TV1)* / **1.000** *(TV2)* | — | **0.295** *(TV3)* / **0.333** *(TV4)* | `c01` vượt chuẩn ≥ 0.85; `c05` cần TV3/TV4 rework theo `teamA_c05_team_gold.xml` |
| **Độ lệch polyline `lane`** | 9.74 px | 9.74 px | — | 18.88 px *(vs gold)* | Còn > 5 px, cần chỉnh thêm keyframe |
| **Kappa `traffic_sign.group`** | 0.000 | **1.000** | — | — | Khắc phục hoàn toàn sau `CR-T009-02` |
| **Kappa `lane.position`** | 0.000 | **1.000** | — | — | Khắc phục hoàn toàn sau `CR-T009-01` |
| **ID switch (QCV-21)** | 0 | **0** | 19 | **0** *(TV3 vs TV4)* / **5** *(vs gold)* | Giảm mạnh từ 19 → 0 sau khi gộp Shape lẻ thành Track |
| **Flicker (QCV-22)** | 0 | **0** | 0 | **2** *(TV3)* / **0** *(TV4)* | Lộ 2 lần đổi thuộc tính trong track vừa gộp của TV3, cần sửa ở Rework |
