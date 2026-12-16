# Báo cáo cá nhân · Day 28

- MSSV: `2A202603246`
- Họ và tên: Nguyễn Hoàng Nhân
- Mã nhóm và vai trò: `NHOM36` (Nhóm 36) — **P4 · Trưởng báo cáo**

## Việc đã thực hiện

- **T4 (Phân loại mẫu 40 episode & phản biện chéo — [`ket-qua/triage.json`](../../ket-qua/triage.json), [`ket-qua/sample40.json`](../../ket-qua/sample40.json)):**
  - Theo phân công trong [`TEAM.md`](../../TEAM.md), khối `#31–40` (`fp: 4`, `miss: 6`) được hoàn tất `10/10` ca trong `ket-qua/triage.json` với phân bố **`MDL = 1`, `PRC = 3`, `SNS = 4`, `LBL = 2`** (`7/10` ca có phản biện chéo `PB:` từ Nguyễn Thế Anh).
  - Thực hiện phản biện chéo theo vòng cho khối `#1–10` của Đàm Trần Minh Quang: **`7/10`** ca có vết `PB: Nguyễn Hoàng Nhân` trong `ket-qua/triage.json` (`7` đồng ý, `0` đổi mã; vượt mức yêu cầu `≥ 5` ca).
- **T6 (Báo cáo nhóm, quyết định & slide):** Theo phân công P4 trong [`TEAM.md`](../../TEAM.md), các đầu ra T6 trong repo gồm [`report/team/group_report.md`](./group_report.md), [`ket-qua/decision.md`](../../ket-qua/decision.md) và [`ket-qua/present.pdf`](../../ket-qua/present.pdf). Nội dung tổng hợp từ số liệu tái lập ([`ket-qua/metrics_repro.md`](../../ket-qua/metrics_repro.md)), cắt lát ([`ket-qua/slices.md`](../../ket-qua/slices.md)), phân loại mẫu và sửa nhãn của nhóm.
- **T7 (Hoàn tất cá nhân):** Chuẩn bị hoàn thành và gửi exit ticket 3 câu qua kênh do coach thông báo *(nhóm không phải thuyết trình trên lớp)* và nộp URL repo nhóm lên LMS.

## Kiểm chứng và điều đã học

- **Kết quả đã đối chiếu và cách kiểm:**
  - Theo các bảng kết quả trong hồ sơ nhóm, recall gộp giảm từ `83,4% (5683/6816)` ở `v1` xuống `79,8% (5438/6816)` ở `v2`, giảm `3,6` điểm phần trăm; `IDSW` tăng từ `49` lên `94` (`--consecutive-idsw`: `27 → 51`).
  - Khi gán trọng số `2` cho `Class 4` và `Class 5` (trọng số `1` cho `Class 1–3`), recall có trọng số giảm từ `83,5% (7231/8658)` xuống `78,1% (6762/8658)`, giảm `5,4` điểm phần trăm. `Class 5` giảm mạnh nhất: `84,5% (441/522)` xuống `44,3% (231/522)` (`-40,2` điểm phần trăm). Các số liệu này hỗ trợ quyết định **Rework** đối với `v2`, kèm yêu cầu xử lý lỗi nhãn (`LBL`) và đồng bộ dữ liệu (`PRC`) trước khi đánh giá phát hành lại.
  - Mẫu `40` episode gồm `14 MDL`, `14 SNS`, `9 LBL` và `3 PRC` (trong đó riêng `size` có `5/5` ca thuộc `Class 3`). Đây là phân bố nguyên nhân trong mẫu phân tầng `v2`, không phải tỷ lệ nguyên nhân của toàn bộ tập và không thể dùng trực tiếp để phân bổ mức giảm recall `v1 → v2`.
  - **Phạm vi kiểm chứng:** Các số liệu trên được đối chiếu từ những tệp kết quả tổng hợp và thống kê `TEAM.md` / `ket-qua/triage.json` đang có trong repo; báo cáo này không khẳng định đã tự tái chạy `evalkit` trên gói dữ liệu nguồn `student_pack/`.
- **Điều đã học:** Cần đọc chỉ số theo từng class kèm tử số/mẫu số, trình bày `IDSW` tách riêng khỏi recall, đối chiếu phản biện chéo theo bằng chứng số liệu và nêu rõ giới hạn của cách lấy mẫu phân tầng thay vì kết luận chỉ từ recall gộp.
