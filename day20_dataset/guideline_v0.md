# Guideline Road v0 · Gán nhãn video · Day 20

Đây là guideline pilot của nhóm cho video giao thông Việt Nam. Giữ nguyên taxonomy Road của lớp (Road v2.0/Day 11); v0 chọn 5 lớp chính phù hợp với dữ liệu nhóm, thống nhất cách gán theo chuỗi frame và ghi các ca chưa rõ. Khi quy tắc ở đây chưa đủ, không tự suy diễn thành quy tắc chung: ghi clip/frame vào edge-case log và gửi đề xuất để coach duyệt.

## Thẻ đặc tả

| Mục | Nội dung |
|---|---|
| Phiên bản | v0 · Bản pilot, chờ đo đồng thuận và coach review |
| Nhóm / ngày | Team A (4 thành viên) · 04/12/2026 |
| Phạm vi | 10 video khác nhau (Creative Commons), mỗi video lấy 1 đoạn liên tục 4 giây; 10 clip × 20 frame = 200 frame, lấy 5 fps, rộng 1280 px; dùng CVAT for video 1.1 |
| Bộ lớp pilot | **5 lớp chính:** `lane`, `road_curb`, `drivable`, `traffic_light`, `traffic_sign` |
| Lý do chọn 5 lớp | 10 clip của nhóm gồm 3 clip hẻm/đường nhỏ không vạch (`c01`–`c03`), 3 clip giao lộ có đèn (`c04`, `c05`, `c10` ban đêm), 2 clip đường vạch rõ (`c06`, `c07`) và 2 clip nhiều biển báo (`c08`, `c09`). 5 lớp này bao phủ toàn bộ hình học mặt đường (`drivable`, `lane`, `road_curb`) và tín hiệu điều khiển giao thông (`traffic_light`, `traffic_sign`) xuất hiện thường xuyên nhất. |
| Taxonomy Road | `lane`, `road_curb`, `crosswalk`, `drivable`, `traffic_light`, `traffic_sign`, `stop_line`, `road_arrow`, `road_text` |
| Ngoài phạm vi / vùng không gán | Ô tô, xe máy, xe tải, xe buýt, xe đạp, người đi bộ; biển số, khuôn mặt; **tay lái, gương chiếu hậu, giá đỡ điện thoại trên xe máy** (`c02`, `c05`, `c07`, `c09`); **nắp capo và khung kính lái** (`c06`); chữ giờ/tốc độ/GPS in trên hình; vết bẩn trên kính |
| Người giữ guideline | Guideline owner của nhóm; thay đổi quy tắc phải qua form và coach duyệt |
| Đầu ra | CVAT video 1.1 cho từng annotator; 2 overlap clip (`c01`, `c05` · 20 frame/clip); guideline v0; edge-case log (Task 1 có ít nhất 3 dòng) |

Bộ 10 clip của nhóm đáp ứng đủ 4 loại cảnh bắt buộc (3 clip hẻm/vạch mờ, 3 giao lộ có đèn gồm 1 clip ban đêm 4K `c10`, 2 đoạn vạch rõ, 2 đoạn nhiều biển báo). Chỉ gán 5 lớp đã thống nhất cho tất cả clip trong lượt này. Nếu lớp không xuất hiện, ghi “không xuất hiện” sau khi xem hết clip. Không tạo lớp hoặc thuộc tính mới. Chỉ đưa vào CVAT clip có nguồn/giấy phép Creative Commons hợp lệ đã ghi trong `sources.csv`.

Video đầu vào quay ngang, hướng về trước từ camera gắn cố định trên ô tô/xe máy; video gốc từ 720p–4K, frame xuất rộng 1280 px và thấy rõ mặt đường ở nửa dưới hình. Đã loại 1 clip mưa lớn quá mờ không thấy mặt đường và 2 clip quay nghiêng sang hông xe. Lưu dữ liệu trong Drive lớp, không đăng công khai; làm mờ biển số và khuôn mặt trên ảnh đưa vào form hoặc bảng chung.

## 1. Gán gì, vẽ hình gì, dạng gì

| Label | Dạng trong CVAT | Vẽ cái gì / phân biệt với lớp gần nhất | Thuộc tính |
|---|---|---|---|
| `lane` | Polyline hở | Một vạch sơn dọc phân chia làn hoặc đánh dấu mép phần xe chạy. Đặt đường trên tâm vệt sơn. Vạch đứt vẫn là một track; không tạo track riêng cho từng đoạn sơn. Vạch sơn mép đường vẫn là `lane`, không phải `road_curb`. | `position`: L1, R1, L2, R2, other · `style`: solid, dashed · `color`: white, yellow, other · `kind`: single, double |
| `road_curb` | Polyline hở | Mép vật lý của mặt đường như bó vỉa hoặc lề khi ranh giới không phải vạch sơn. Không vẽ cả bề mặt vỉa hè. Nếu thấy rõ cả curb và vạch sơn, gán riêng hai đối tượng. | Không có |
| `drivable` | Polygon kín | Phần mặt đường xe có thể đi nếu đường trống. Đây là vùng, khác `lane`/`road_curb` là đường biên. Không gồm vỉa hè, lề, dải đỗ xe sát lề trong vùng `direct`, thân xe mình. Không khoét lỗ quanh xe khác đang che mặt đường. | `area_type`: direct, alternative |
| `traffic_light` | Rectangle / box | Cả vỏ cụm đèn, box sát mép vỏ; không gồm cột/cần treo. `color` chỉ màu bóng đèn đang sáng, không phải màu vỏ. Một cụm vật lý là một track. | `color`: red, yellow, green, off, unknown · `type`: vehicle, pedestrian, beacon · `facing`: front, side, back |
| `traffic_sign` | Rectangle / box | Cả tấm biển, box sát mép tấm, không gồm cột. Biển phụ là một track riêng. Không gán hình biển in trên xe hoặc bảng quảng cáo. | `group`: prohibitory, mandatory, warning, information, supplementary, other · `facing`: front, side, back |

## 2. Thứ tự làm trên mỗi clip

1. Xem `contact_sheet.jpg`/trọn clip, thống nhất 5 lớp chính, lý do chọn và vùng không gán. Mỗi người gán thử 1 frame pilot; ghi điểm mơ hồ vào `edge_cases.csv` (đã có sẵn 3 dòng từ Task 1–2) rồi mới chia lượt gán.
2. Gán các tuyến `lane` từ gần xe ra xa; gán `road_curb` nếu mép vật lý nhìn thấy và không phải vạch sơn.
3. Gán `drivable`: vùng `direct` trước, rồi `alternative` nếu có làn cùng chiều kế bên rõ ràng.
4. Gán `traffic_light` và `traffic_sign`, sau đó điền thuộc tính cho từng track.
5. Rà toàn timeline: ID, frame bắt đầu/kết thúc, occlusion, keyframe/nội suy và thuộc tính theo thời gian.
6. Ghi mọi bất đồng hoặc quy tắc chưa rõ vào `edge_cases.csv` với clip và frame cụ thể.

## 3. Quy tắc theo lớp và theo thời gian

### Làn và mép đường (`lane`, `road_curb`)

- Vẽ `lane` trên tâm vệt sơn, không trên mép vạch. Đi từ gần xe ra xa; thêm điểm tại đoạn cong. Dừng ở điểm xa nhất còn nhìn thấy, không kéo tới chân trời.
- Vạch đứt là một polyline theo tuyến vạch, không phải mỗi đoạn sơn một track. Nối qua chỗ đứt do sơn đứt nếu tuyến vẫn nhận ra được.
- `position` tính theo các vạch quanh làn xe đang đi: L1/R1 là hai vạch gần nhất ở hai bên, L2/R2 là vạch kế tiếp phía ngoài; dùng `other` khi không xác định được vị trí theo quy ước này.
- Chỉ gán `road_curb` cho ranh giới vật lý của mặt đường (bó vỉa/lề), không đổi vạch sơn mép đường thành curb.
- Khi xe máy/xe/người che phần tử đường, không gán vật che; giữ track của phần tử đường và bật `occluded` tại frame bị che. Nối qua đoạn che nếu xác định được đó vẫn là cùng tuyến.

### Vùng đường (`drivable`)

- `drivable` theo nguyên tắc “đi được nếu đường trống”; xe đang chạy trong vùng không làm thay đổi ranh giới vùng. Không gồm thân xe/đầu xe/gương chiếu hậu của camera, vỉa hè, lề, dải đỗ xe sát lề trong `direct`.
- Vẽ polygon sát ranh giới nhìn thấy. Nếu xe che ranh giới ở đoạn ngắn, nội suy theo phần ranh giới thấy trước/sau; nếu xe ở xa che kín phần đường phía sau thì dừng cạnh trên sát bánh xe, không đoán qua đoạn dài.
- `direct` là vùng/làn xe đang đi; `alternative` là làn cùng chiều kế bên. Không gán đường ngược chiều vào `alternative`.

### Đèn và biển (`traffic_light`, `traffic_sign`)

- Box sát phần vỏ đèn hoặc mép tấm biển; không gồm trụ/cần treo. Vật bị cắt ở mép khung: box dừng tại mép khung, chỉ gán nếu vẫn nhận biết được lớp.
- Với đèn, dùng màu bóng đang sáng tại frame đó (`off` nếu không sáng, `unknown` nếu không đọc được). Đổi màu theo thời gian chỉ khi có bằng chứng đèn thực sự chuyển pha.
- Với biển, phân loại `group` theo chức năng (QCVN 41). Biển phụ là box/track riêng và `group=supplementary`.
- Chỉ gán đối tượng đạt chiều cao tối thiểu 8 px.

### Track và nội suy video

- Một ID cho cùng một đối tượng xuyên clip; không đổi ID chỉ vì rung camera, vạch đứt hoặc che khuất tạm thời.
- Track bắt đầu ở frame đầu tiên đối tượng xuất hiện và kết thúc ở frame cuối cùng còn thấy (`outside="1"` khi ra khỏi khung).
- Dùng keyframe (cách đều ~5 frame) + nội suy bằng CVAT, rồi rà lại tất cả các frame giữa để tránh trôi/nhảy hình quá 10 px.
- Giữ thuộc tính ổn định, không để nhấp nháy (flicker).
- Trên 2 overlap clip (`c01`, `c05`), annotator làm độc lập, không xem/sửa nhãn của nhau trước Task 5.

## 4. Ca còn chưa rõ (ghi nhận cho v0 → chờ đo IAA & gửi form lên v1)

- Ngưỡng che khuất tối đa (bao nhiêu frame) khi xe máy che kín vạch làn để giữ ID cũ thay vì mở track mới.
- Ngưỡng bật `occluded` cho vùng `drivable` khi có xe chạy trên đường VN (hầu như frame nào cũng có xe).
- Cách xử lý cụm nhiều biển phụ gắn sát nhau dưới biển chính ở kích thước nhỏ (`c09`, `c01`).

## 5. Lịch sử phiên bản

| Phiên bản | Thay đổi | Lý do |
|---|---|---|
| v0 · 04/12/2026 | Chọn 5 lớp pilot (`lane`, `road_curb`, `drivable`, `traffic_light`, `traffic_sign`) theo 10 clip của nhóm; bổ sung vùng không gán (đầu xe máy/gương/điện thoại, nắp capo) và danh sách ca cần chốt | Bản đầu để gán thử, chạy pre-label và đo đồng thuận Round 1 |
