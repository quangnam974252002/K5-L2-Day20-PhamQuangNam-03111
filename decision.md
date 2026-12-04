Nhóm: T009   Guideline: v1   Ngày: 04/12/2026   Dữ liệu: 10 clip / 200 frame (0 tự quay, 10 Creative Commons)
Mẫu kiểm: 80 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 7.5% (6/80, giảm từ 15.0% sau khi fix c07) · lỗi nhẹ: 11 · lỗi dữ liệu (QCD-25..27): 0
Đồng thuận (2 overlap clip v0 → v1): c01 F1 0.878 → 0.915 (kappa group & position 0.000 → 1.000, ID switch 0); c05 ID switch 19 → 0, F1 0.225 (đã chốt team-gold)
Quyết định: Rework — lý do: Dù c01 đã đạt F1 = 0.915 (vượt 0.85) và c07 đã hết lỗi QCV-21, tỉ lệ lỗi chính trên mẫu kiểm vẫn là 7.5% (6/80 > ngưỡng 5%) do c09–c10 (TV4) còn thiếu lớp lane/road_curb và c05 cần TV4 gán bổ sung theo team-gold.
Rủi ro còn lại: Chỉ cần bổ sung nhanh track lane/road_curb trên c09, c10 (và c05 của TV4) trong CVAT local rồi chạy lại kiểm mẫu QC 2 để đưa lỗi chính về ≤ 5% là đủ điều kiện chuyển sang Release.
