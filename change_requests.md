# 3 Form đề xuất sửa Guideline (Task 5 · Nhóm T009)

*(Copy từng mục dưới đây điền vào Google Form của lớp để Coach duyệt).*

---

## Form 1: `CR-T009-01` — Quy ước phân biệt `road_curb` vs `lane` mép đường, `lane.position` và bắt buộc dùng chế độ Track
- **team:** `T009`
- **proposer:** Guideline owner (Nhóm T009)
- **evidence:** `c01 f00–f19` (`road_curb` F1 = 0.000; `lane.position` kappa = 0.000; độ lệch polyline 9.74 px); `c05 f00–f19` (19 ID switch do vẽ Shape lẻ 158 track/158 hình).
- **current_rule:** `R-A-TRK-01` & Mục 1 v0 chỉ ghi ngắn "`road_curb` là mép vật lý, không phải vạch sơn" và mặc định `position=L1`.
- **problem:** Hai người hiểu khác nhau khi bó vỉa sát vạch sơn mép đường (TV2 gán `road_curb`, TV1 không gán), dễ quên đổi mặc định `L1` sang `R1` cho vạch bên phải, và vẽ nhầm chế độ Shape khiến đổi ID mỗi frame.
- **proposed_rule:**
  1. Nếu sát vỉa hè chỉ có mép bó vỉa/gờ bê tông cao ≥ 5 cm → gán `road_curb`; nếu có cả vạch sơn mép đường và bó vỉa rõ cách nhau ≥ 5 px → gán cả 2 track riêng.
  2. Bắt buộc kiểm tra `lane.position` theo làn xe đang chạy: bên trái gần nhất = `L1`, bên phải gần nhất = `R1` (tuyệt đối không để mặc định CVAT khi chưa đối chiếu).
  3. Bắt buộc dùng chế độ **Track** (cấm Shape lẻ) cho mọi đối tượng xuất hiện ≥ 2 frame; kiểm độ lệch tâm vạch ≤ 5 px.
- **impact:** Ảnh hưởng 4 track `lane`/`road_curb` trên `c01`, toàn bộ clip `c05` (TV3 & TV4) và 9 track `road_curb` 1-frame trên `c07` (TV3).

---

## Form 2: `CR-T009-02` — Bắt buộc phân nhóm `traffic_sign.group` theo QCVN 41 (không để mặc định `other`)
- **team:** `T009`
- **proposer:** Reviewer (Nhóm T009)
- **evidence:** `c01 f00–f13` (`traffic_sign` F1 = 1.000 nhưng `traffic_sign.group` kappa = 0.000: TV1 để mặc định `other` cho cả 2 biển, TV2 gán đúng `prohibitory` + `supplementary`); `c09 f00–f08` (cụm 4 biển QCVN 41).
- **current_rule:** `R-A-ATTR-05` ghi giá trị mặc định CVAT là `other`, không có bảng tra nhanh 5 nhóm QCVN 41.
- **problem:** Annotator giữ nguyên giá trị mặc định `other` thay vì chọn nhóm theo chức năng biển báo, làm tụt Cohen's kappa về 0 dù vẽ khung đúng 100%.
- **proposed_rule:** Bổ sung bảng tra nhanh QCVN 41 trong Guideline v1: biển tròn viền đỏ = `prohibitory`, biển tròn nền xanh = `mandatory`, biển tam giác vàng viền đỏ = `warning`, biển chữ nhật xanh = `information`, biển phụ chữ nhật trắng/xanh gắn dưới biển chính = `supplementary`. Chỉ dùng `other` khi biển không thuộc 5 nhóm trên hoặc quá mờ không đọc được chức năng.
- **impact:** Ảnh hưởng 2 track `traffic_sign` (28 khung) trên `c01` và 3 track `traffic_sign` trên `c09`.

---

## Form 3: `CR-T009-03` — Điều kiện gán `drivable` (`direct` vs `alternative`) và ngưỡng bật `occluded`
- **team:** `T009`
- **proposer:** Annotator 1 (Nhóm T009)
- **evidence:** `c01 f15–f19` (`drivable` F1 = 0.800: TV1 vẽ thêm 2 track `alternative`, TV2 chỉ vẽ `direct`); `c05 f00–f19` (`drivable` F1 = 0.488: TV3 tách thành 62 polygon, TV4 vẽ 20 polygon `direct`).
- **current_rule:** Mục 1 v0 ghi "`alternative` là làn cùng chiều bên cạnh nếu yêu cầu" và `R-A-OCC-02` không nêu ngưỡng che khuất tối đa.
- **problem:** Cụm từ "nếu yêu cầu" quá mơ hồ khiến người vẽ thêm `alternative`, người chỉ vẽ `direct`; đồng thời chưa thống nhất khi nào dừng polygon trước xe ở xa và khi nào bật `occluded`.
- **proposed_rule:**
  1. Trên đường 1 làn hẹp/hẻm không phân làn (`c01`–`c03`, `c05`): chỉ gán **1 track `drivable` duy nhất với `area_type=direct`** cho toàn bộ mặt đường xe chạy được theo chiều đi; chỉ gán `alternative` khi có làn cùng chiều tách biệt rõ bằng vạch phân làn (`c04`, `c08`, `c09`).
  2. Không khoét lỗ quanh xe nằm giữa vùng đường; nếu xe ở xa che kín toàn bộ ranh giới đường phía sau thì dừng cạnh trên polygon sát chân bánh xe.
  3. Chỉ bật `occluded` cho `drivable` khi xe khác che ≥ 20% diện tích vùng hoặc che khuất ranh giới làn; với `lane`/`road_curb`, giữ nguyên ID cũ nếu bị xe máy che ≤ 4 frame liên tiếp, che > 4 frame không rõ tuyến thì mở track mới.
- **impact:** Ảnh hưởng 2 track `alternative` (10 khung) trên `c01` và toàn bộ các polygon `drivable` trên `c05` (TV3).
