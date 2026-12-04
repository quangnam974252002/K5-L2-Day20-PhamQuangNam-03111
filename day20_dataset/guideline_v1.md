# Guideline v1 · Nhóm T009 · Road v2.0 · 04/12/2026

> Bản cập nhật sau đo đồng thuận v0 và đề xuất sửa đổi (`CR-T009-01` → `CR-T009-03`). Xuất PDF khi nộp (`guideline_v1.pdf`). Chỉ gán phần tử đường, không gán xe, người.

## 1. Lớp cốt lõi (5 lớp) và quy ước bắt buộc

| Lớp | Kiểu | Thuộc tính | Quy ước cập nhật v1 |
|---|---|---|---|
| `lane` | Polyline | `position` L1/R1/L2/R2/other; `style` solid/dashed; `color` white/yellow/other; `kind` single/double | Đi trên tâm nét sơn (lệch ≤ 5 px); vạch đứt 1 track. Bắt buộc chọn đúng `L1` (trái gần nhất) / `R1` (phải gần nhất), **cấm để mặc định CVAT** (`CR-T009-01`). |
| `road_curb` | Polyline | Không có | Mép vật lý cao ≥ 5 cm (bó vỉa/dải phân cách). Nếu có cả vạch sơn mép và bó vỉa cách nhau ≥ 5 px → gán cả 2 track riêng (`CR-T009-01`). |
| `drivable` | Polygon | `area_type` direct/alternative | Hẻm/đường hẹp không phân làn (`c01`–`c03`, `c05`): chỉ gán **1 track `direct`**. Chỉ gán `alternative` khi có làn cùng chiều tách biệt rõ bằng vạch làn (`c04`, `c08`, `c09`). Dừng sát bánh xe nếu xe ở xa che kín ranh giới phía sau (`CR-T009-03`). |
| `traffic_light` | Rectangle | `color` red/yellow/green/off/unknown; `type` vehicle/pedestrian/beacon; `facing` front/side/back | Box ôm sát vỏ đèn, bỏ cột/cần; giữ `type` ổn định, chỉ đổi `color` khi đèn chuyển pha thật. |
| `traffic_sign` | Rectangle | `group` prohibitory/mandatory/warning/information/supplementary/other; `facing` front/side/back | Phân nhóm QCVN 41: tròn đỏ=`prohibitory`, tròn xanh=`mandatory`, tam giác vàng=`warning`, chữ nhật xanh=`information`, biển phụ=`supplementary`. Chỉ dùng `other` khi quá mờ không rõ chức năng (`CR-T009-02`). |

**Vùng không gán:** `crosswalk`, `stop_line`, `road_arrow`, `road_text`, xe/người, biển số/mặt người, chữ giờ/tốc độ/GPS chèn trên ảnh, tay lái/gương chiếu hậu/giá đỡ điện thoại xe máy (`c02`, `c05`, `c07`, `c09`), nắp capo (`c06`) và vết bẩn kính.

## 2. Năm quy tắc video (cập nhật v1)

1. **[R-A-TRK-01 · ID & Chế độ Track]** Bắt buộc vẽ bằng chế độ **Track** (cấm Shape lẻ) cho mọi đối tượng xuất hiện ≥ 2 frame; xuất đúng định dạng **`CVAT for video 1.1`**. Cùng vật thể giữ 1 ID suốt clip (`CR-T009-01`).
2. **[R-A-OCC-02 · Bị che & Ngưỡng nối track]** `lane`/`road_curb` bị xe che ≤ 4 frame liên tiếp mà còn nhận ra tuyến → giữ ID cũ, bật `occluded`; che > 4 frame không rõ tuyến → mở track mới. `drivable` không khoét lỗ quanh xe; chỉ bật `occluded` cho `drivable` khi xe che ≥ 20% diện tích vùng hoặc che mất ranh giới làn (`CR-T009-03`).
3. **[R-A-END-03 · Kết thúc]** Kết thúc ở frame cuối còn thấy (`outside="1"` ở frame kế tiếp); không kéo shape ra ngoài khung.
4. **[R-A-NEW-04 · Track mới]** Vật thể khác mở ID mới; biển phụ là track riêng (`group=supplementary`). Không gộp nhiều biển vào 1 box (`CR-T009-02`).
5. **[R-A-ATTR-05 · Thuộc tính & Checklist trước export]** Không để thuộc tính nhảy qua lại (flicker = 0). Trước khi export, bắt buộc rà đủ 5 lớp xuất hiện trên clip và kiểm tra lại mọi thuộc tính mặc định (`position`, `group`, `color`) (`CR-T009-01`, `CR-T009-02`).

## 3. Lịch sử phiên bản (tóm tắt)
- **v0 (04/12/2026):** Chọn 5 lớp cốt lõi, 5 quy tắc video ban đầu và vùng không gán.
- **v1 (04/12/2026):** Cập nhật theo `CR-T009-01` (Track bắt buộc, `road_curb` vs `lane`, `L1/R1`), `CR-T009-02` (bảng tra `traffic_sign.group` QCVN 41), `CR-T009-03` (quy ước `direct`/`alternative` và ngưỡng `occluded` ≤ 4 frame).
