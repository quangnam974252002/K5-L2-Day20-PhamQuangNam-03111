# Báo cáo đánh giá Pre-label · Task 2 (Lab Ngày 20)

- **Clip thử nghiệm:** `c09` (20 frame · 5 fps · 1280×720 · giao lộ có nhiều biển báo, vạch làn và bó vỉa tại Nha Trang).
- **File kết quả nạp CVAT:** `prelabel/teamA_c09_prelabel_sam.xml` (định dạng CVAT for video 1.1).
- **Ảnh minh hoạ:** `prelabel/c09_sam_preview.jpg`.
- **Script thực thi:** `code/run_prelabel_sam.py`, `code/run_prelabel.py`.

## 1. Model sử dụng theo từng lớp

| Lớp nhãn (Road v2.0) | Model pre-label | Cấu hình |
|---|---|---|
| `drivable` (polygon) | **MobileSAM** (`mobile_sam.pt`) | Point prompt mặt đường phía trước xe + điểm âm tại bầu trời và đầu xe máy; đơn giản hoá polygon (`approxPolyDP`, TB 27,4 đỉnh/frame) |
| `traffic_light`, `traffic_sign` (box) | **YOLOv8n** (`yolov8n.pt`, COCO) + ByteTrack | `conf >= 0.15`, lọc lớp COCO `traffic light` (9) và `stop sign` (11) |
| `lane`, `road_curb` (polyline) | Không chạy pre-label (gán tay) | Model COCO và SAM không hỗ trợ trực tiếp polyline vạch làn/bó vỉa mảnh |

## 2. Kết quả đếm trên clip `c09`

Tổng số track model sinh ra: **4 track** (1 track `drivable` của MobileSAM + 3 track box của YOLOv8n).

| Loại đánh giá | Số track | Tỉ lệ (trên 4 track model sinh) | Chi tiết |
|---|---:|---:|---|
| **Giữ (Accept)** | 0 | 0% | Không có track nào đúng hoàn toàn mà không cần chỉnh |
| **Sửa (Edit)** | 1 | 25% | Track #0 (`drivable`, 20/20 frame): bám ranh giới đường tốt và tự né đầu xe máy/gương chiếu hậu, nhưng cần kéo thẳng polygon qua xe bán tải và xe máy ở frame 6–19 (theo Guideline v0 không khoét lỗ quanh xe) |
| **Xoá (Delete)** | 3 | 75% | Track #1 & #2 (`traffic_light`, frame 0 & 1, conf 0.28): nhận nhầm cụm biển báo xanh thành đèn giao thông; Track #3 (`traffic_sign`, frame 8, conf 0.15): sai/đứt chỉ tồn tại 1 frame |
| **Bỏ sót (Missed)** | ≥ 8 | — | Model không phát hiện cụm 4 biển báo QCVN 41 (frame 0–8), vạch làn đứt/liền (`lane`), bó vỉa dải phân cách (`road_curb`), vạch qua đường (`crosswalk`) |

- **Số ID switch trước khi sửa:** **1** (cùng cụm biển báo màu xanh ở frame 0 và frame 1 bị YOLOv8n tách thành 2 track ID riêng).

## 3. Ba chỗ model bỏ sót / sai điển hình trên cảnh Việt Nam (đã đưa vào `edge_cases.csv`)

1. **Bỏ sót toàn bộ cụm 4 biển báo QCVN 41 (`c09`, f00–f08):** Biển cấm đi ngược chiều, biển hiệu lệnh tròn xanh và 2 biển phụ xe máy/ô tô nằm rất rõ trước camera nhưng YOLOv8n (COCO) chỉ biết lớp `stop sign` nên bỏ sót 100%, thậm chí nhận nhầm biển xanh sang `traffic_light` ở f00–f01.
2. **SAM khoét lỗ quanh xe đang chạy trong vùng `drivable` (`c09`, f06–f19):** MobileSAM tách mặt đường theo bề mặt nhìn thấy nên cắt lõm quanh chiếc xe bán tải và xe máy phía trước, trái với quy tắc Road v0 (*"đi được nếu đường trống, không khoét lỗ quanh xe khác"*).
3. **Không sinh được hình học vạch & mép đường (`c09`, f00–f19):** Cả YOLOv8n và MobileSAM đều bỏ sót hoàn toàn các đối tượng dạng đường mảnh (`lane` vạch đứt giữa đường, vạch mép, và `road_curb` bó vỉa dải phân cách).

## 4. Chốt phương án Pre-label cho Round 1

- **Quyết định:** Không sử dụng YOLOv8n (COCO) cho Round 1 vì tỉ lệ xoá 100% (3/3 track) và bỏ sót gần như toàn bộ biển báo Việt Nam, tốn công xoá hơn là vẽ mới.
- **Hướng làm Round 1:** Chỉ tận dụng **MobileSAM** để gợi ý khung polygon `drivable` (sau đó sửa nhanh các đỉnh bị khoét quanh xe), còn các lớp `lane`, `road_curb`, `traffic_light`, `traffic_sign` gán tay bằng **Track + Keyframe + Nội suy** trên CVAT để đảm bảo đúng ID và đúng quy tắc QCVN 41.
