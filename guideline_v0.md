# Guideline v0 · Nhóm T009 · Road v2.0 · 04/12/2026

> Tối đa một trang. Xuất PDF khi nộp (guideline_v0.pdf). Chỉ gán phần tử đường, không gán xe, người.

## 1. Lớp cốt lõi (5 lớp) và lý do

| Lớp | Kiểu | Thuộc tính | Vì sao chọn (theo clip của nhóm) |
|---|---|---|---|
| `lane` | Polyline | `position` L1/R1/L2/R2/other (L1); `style` solid/dashed (dashed); `color` white/yellow/other (white); `kind` single/double (single) | Vạch rõ c06–c07; vạch bị che ở c09. |
| `road_curb` | Polyline | Không có | Curb/lề/dải phân cách c07–c09. |
| `drivable` | Polygon | `area_type` direct/alternative (direct) | Hẻm c01–c03 và phố/giao lộ c04–c10. |
| `traffic_light` | Rectangle | `color` red/yellow/green/off/unknown (unknown); `type` vehicle/pedestrian/beacon (vehicle); `facing` front/side/back (front) | Giao lộ c04–c05; đèn đêm c10. |
| `traffic_sign` | Rectangle | `group` prohibitory/mandatory/warning/information/supplementary/other (other); `facing` front/side/back (front) | Nhiều biển c05, c08–c09; biển phụ c09. |

Các giá trị trong ngoặc là mặc định CVAT. `lane` đi trên tâm nét sơn (vạch đứt một track); `road_curb` là mép vật lý, không phải vạch sơn. Box ôm sát vỏ đèn/tấm biển, bỏ cột/cần. `drivable` là mặt đường đi được nếu đường trống: `direct` là làn đang đi, `alternative` là làn cùng chiều bên cạnh nếu yêu cầu; không khoét quanh xe. **Vùng không gán:** `crosswalk`, `stop_line`, `road_arrow`, `road_text`, xe/người, biển số/mặt người, chữ giờ/tốc độ/GPS chèn trên ảnh, **tay lái/gương chiếu hậu/giá đỡ điện thoại xe máy** (`c02`, `c05`, `c07`, `c09`), **nắp capo** (`c06`) và vết bẩn trên kính.

## 2. Năm quy tắc quan trọng nhất cho video

Mỗi quy tắc có hành vi, tiêu chí kiểm, ví dụ dương/âm, nguồn và phiên bản.

1. **[R-A-TRK-01 · ID]** Cùng vật thể giữ một ID suốt đoạn nhận diện được; vạch đứt không tách theo nét. **Đạt:** một ID/vật thể. **`+`** cùng ID; **`-`** tách cùng vật thể thành hai ID. **Nguồn:** Road v2.0; v0.
2. **[R-A-OCC-02 · Bị che]** Lane/curb bị xe che nhưng còn nhận ra tuyến: giữ ID, bật `occluded` ở frame đó. `drivable` là vùng đi được nếu đường trống, không khoét quanh xe. **Đạt:** không gán xe/lỗ trong polygon. **`+`** polygon liền qua xe; **`-`** khoét lỗ quanh xe. **Nguồn:** Road v2.0; v0.
3. **[R-A-END-03 · Kết thúc]** Kết thúc ở frame cuối còn thấy; không kéo shape ngoài ảnh/clip. **Đạt:** không có shape sau khi vật rời khung. **`+`** chỉ giữ shape khi còn thấy; **`-`** giữ shape ngoài đoạn thấy. **Nguồn:** Road v2.0; v0.
4. **[R-A-NEW-04 · Track mới]** Vật thể khác mở ID mới; biển phụ là track riêng. Chỉ nối sau che khi chắc cùng vật thể, nếu không ghi log. **Đạt:** một track/vật thể. **`+`** tách cụm vật thể; **`-`** gộp cụm thành một box. **Nguồn:** Road v2.0/track; v0.
5. **[R-A-ATTR-05 · Thuộc tính]** Chỉ đổi `lane.position/style/color/kind`, `drivable.area_type`, `traffic_light.color/facing` hoặc `traffic_sign.facing` giữa frame khi hình ảnh xác nhận; giữ `traffic_light.type` và `traffic_sign.group` ổn định trên track. Đèn không rõ màu dùng `unknown`. **Đạt:** không đổi do frame mờ. **`+`** giữ màu khi cùng pha; **`-`** nhận sai thuộc tính do nhiễu. **Nguồn:** Road v2.0; v0.

## 3. Ca chưa rõ (ghi vào `edge_cases.csv`)
- **Ranh giới `road_curb` vs vạch mép `lane` và điều kiện gán `drivable` (`alternative`):** Khi mép đường có bó vỉa thấp hoặc chỉ có vạch sơn mờ (`c01`, `c05`) và khi nào cần vẽ thêm vùng `alternative` cạnh làn `direct`.
- **Ngưỡng bật `occluded` và ngưỡng số frame che khuất tối đa:** Khi xe máy/ô tô che một phần vùng `drivable` hoặc che kín vạch làn nhiều frame liên tiếp, bao nhiêu frame thì giữ ID cũ hay mở track mới.
- **Phân nhóm `traffic_sign.group` và vị trí `lane.position` trên cảnh Việt Nam:** Cụm biển chính + biển phụ gắn sát nhau (`c01`, `c09`) và quy ước `L1`/`R1` vs `other` trên đường hẹp/hẻm không rõ tim đường.

