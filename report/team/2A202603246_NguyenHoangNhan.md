# Báo cáo cá nhân · Day 28

- MSSV: `2A202603246`
- Họ và tên: Nguyễn Hoàng Nhân
- Mã nhóm và vai trò: `NHOM36` (Nhóm 36) — **P4 · Trưởng báo cáo** (phụ trách T6 theo [TEAM.md](../../TEAM.md))

## Việc đã thực hiện / phần được phân công

- T6 giao P4 tổng hợp báo cáo nhóm một trang, ghi quyết định Release / Hold / Rework và chuẩn bị 5 slide; theo phân công, P4 trình bày slide 1 và 5.
- Trong hồ sơ hiện có [group_report.md](./group_report.md), [decision.md](../../ket-qua/decision.md) và [present.pdf](../../ket-qua/present.pdf). Bản báo cáo này tổng hợp các kết quả được ghi trong những tệp đó cùng [metrics_repro.md](../../ket-qua/metrics_repro.md) và [slices.md](../../ket-qua/slices.md); sự hiện diện của tệp không tự xác nhận ai đã trực tiếp tạo hoặc kiểm chứng chúng.
- Phần tổng hợp tập trung vào so sánh recall, recall có trọng số theo class, phân bố nguyên nhân trong mẫu 40 episode và điều kiện cần trước khi phát hành. Không tự gán cho cá nhân việc phân loại episode hay sửa nhãn do TEAM.md phân công cho thành viên khác.

## Kiểm chứng và điều đã học

Theo số liệu đã ghi trong hồ sơ nhóm, recall thường giảm từ `83,4% (5683/6816)` ở v1 xuống `79,8% (5438/6816)` ở v2, tức `-3,6` điểm phần trăm. Khi gán trọng số `2` cho Class 4 và Class 5, recall có trọng số được báo cáo giảm từ `83,5% (7231/8658)` xuống `78,1% (6762/8658)`, tức `-5,4` điểm phần trăm. Class 5 là lát giảm mạnh nhất: `84,5% (441/522)` xuống `44,3% (231/522)`. Vì vậy hồ sơ nhóm đề xuất **Rework** mô hình v2, đồng thời xử lý các vấn đề nhãn và đồng bộ đã nêu trước khi đánh giá phát hành lại.

Điều rút ra từ việc tổng hợp là recall gộp có thể che khuất mức suy giảm nghiêm trọng ở một class; cần báo cáo tử số/mẫu số theo class, nêu rõ cách chọn trọng số và trình bày IDSW riêng. Mẫu 40 episode mô tả các ca được lấy mẫu, nhưng không thể dùng trực tiếp tỷ lệ nguyên nhân trong mẫu để quy phần trăm suy giảm recall trên toàn tập.

**Lưu ý xác nhận cá nhân:** Nội dung trên là bản nháp dựa trên hồ sơ đang có trong repo, không phải nhật ký xác nhận các thao tác cá nhân. Trước khi nộp, hãy sửa mục “Việc đã thực hiện” cho đúng phần bạn thực sự làm và chỉ giữ các kết quả bạn đã tự kiểm tra hoặc có thể giải trình. Gói `student_pack/` không có trong danh sách tệp hiện tại nên các số liệu nguồn chưa được tái xác minh độc lập ở đây.
