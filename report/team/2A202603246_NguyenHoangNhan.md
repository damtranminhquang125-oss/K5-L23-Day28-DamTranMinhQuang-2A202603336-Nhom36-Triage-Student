# Báo cáo cá nhân · Day 28

- **MSSV:** `2A202603246`
- **Họ và tên:** Nguyễn Hoàng Nhân
- **Nhóm / vai trò:** `NHOM36` — **P4 · Trưởng báo cáo**

## Phần việc phụ trách và đầu ra

Theo phân công trong [TEAM.md](../../TEAM.md), P4 phụ trách chặng T6: tổng hợp báo cáo nhóm, lập quyết định Release / Hold / Rework và chuẩn bị 5 slide. Các đầu ra T6 hiện có trong repo là [báo cáo nhóm](./group_report.md), [quyết định](../../ket-qua/decision.md) và [slide trình bày](../../ket-qua/present.pdf). Nội dung tổng hợp sử dụng kết quả đánh giá và cắt lát do P1 ghi trong [metrics_repro.md](../../ket-qua/metrics_repro.md) và [slices.md](../../ket-qua/slices.md), cùng thống kê mẫu trong báo cáo nhóm.

## Kiểm chứng và điều rút ra

Theo các bảng kết quả trong hồ sơ nhóm, recall gộp giảm từ `83,4% (5683/6816)` ở v1 xuống `79,8% (5438/6816)` ở v2, giảm `3,6` điểm phần trăm. Khi gán trọng số `2` cho Class 4 và Class 5, recall có trọng số được báo cáo giảm từ `83,5% (7231/8658)` xuống `78,1% (6762/8658)`, giảm `5,4` điểm phần trăm. Class 5 giảm mạnh nhất: `84,5% (441/522)` xuống `44,3% (231/522)`. Các kết quả này hỗ trợ quyết định **Rework** đối với v2; báo cáo nhóm cũng yêu cầu xử lý các vấn đề nhãn và đồng bộ dữ liệu trước khi đánh giá phát hành lại.

Mẫu 40 episode được báo cáo gồm `14 MDL`, `14 SNS`, `9 LBL` và `3 PRC`. Đây là phân bố nguyên nhân trong mẫu đã chọn, không phải tỷ lệ nguyên nhân của toàn bộ tập và không thể dùng trực tiếp để phân bổ mức giảm recall. Bài học rút ra là cần đọc chỉ số theo từng class kèm tử số/mẫu số, trình bày IDSW riêng và nêu giới hạn của cách lấy mẫu thay vì chỉ dựa vào recall gộp.

**Phạm vi kiểm chứng:** Các số liệu trên được trích từ những tệp kết quả đang có trong repo; báo cáo này không khẳng định đã tái chạy evalkit trên gói dữ liệu nguồn. Cần đối chiếu dữ liệu nguồn nếu muốn xác nhận độc lập các số liệu.
