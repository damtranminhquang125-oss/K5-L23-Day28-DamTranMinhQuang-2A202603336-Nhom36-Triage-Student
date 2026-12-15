# Báo cáo cá nhân · Day 28

- MSSV: `2A202604038`
- Họ và tên: Nguyễn Quốc Hưng
- Mã nhóm và vai trò: `NHOM36` (Nhóm 36) — **P2 · Trưởng phân loại** (dẫn **T4**, tự phân loại ca `#11–20`, phản biện chéo ≥ 5 ca của `#21–30`, tổng hợp `ket-qua/triage.json` và `ket-qua/sample40.json`)

## Việc đã thực hiện

- **T1 (Khởi động):** Cài đặt `student_pack/` tại gốc repo (ngoài Git) và kiểm tra `python check_setup.py` đạt `"Sẵn sàng."`.
- **T4 · Lấy mẫu và phân công (`ket-qua/sample40.json`):** Chạy `python -m evalkit --sample NHOM36`, thu được **40/1009** episode của bản `v2` (`BEV IoU ≥ 0,3`; gồm `id: 16`, `miss: 12`, `size: 5`, `fp: 4`, `cls: 3`, `yaw: 0`), đối chiếu khớp **40/40** đúng thứ tự với `student_pack/triage_data.js` (`error_triage.html`), lập bảng chia 4 phần (`#1–10` Quang, `#11–20` Hưng, `#21–30` Thế Anh, `#31–40` Nhân) và commit `ket-qua/sample40.json`.
- **T4 · Phân loại 10 ca được giao (`#11–20`):** Hoàn tất **10/10** ca đúng khối `#11–20` (`cls: 2`, `id: 8`) với kết quả **`MDL = 4`, `LBL = 3`, `SNS = 3`, `PRC = 0`**, **10/10** có chữ số trong `evidence`, 0 lỗi định dạng/trùng lặp. Sau phản biện chéo **10/10** ca với Đàm Trần Minh Quang, cả 10 mã đều được giữ nguyên (`0` ca đổi mã).
- **T4 · Phản biện chéo (`#21–30` của Nguyễn Thế Anh):** Đã phản biện **6/10** ca (đạt yêu cầu ≥ 5 ca) và ghi vết `PB:` trong `ket-qua/triage.json` (`6` đồng ý, `0` đổi mã).
- **T4 · Tổng hợp, kiểm tra & bàn giao (`ket-qua/triage.json`):** Phối hợp chốt và kiểm định tệp nhóm `ket-qua/triage.json` đạt **40/40** ca đã gán, **40/40** `evidence` có chữ số, `0` lỗi/trùng lặp/xung đột; tổng hợp toàn mẫu gồm **`MDL = 14`, `SNS = 14`, `LBL = 9`, `PRC = 3`** (tổng cộng **30/40** ca có vết phản biện `PB:`: `#1–10` `7/10`, `#11–20` `10/10`, `#21–30` `6/10`, `#31–40` `7/10`). Danh sách **`9` episode `LBL`** (trên `9` cặp sequence–track khác nhau) phục vụ đầu vào cho Nguyễn Thế Anh (P3) thực hiện T5 (`ket-qua/fixes.csv` gồm `30` thao tác).
- **T7 (Trình bày & chất vấn):** Phụ trách trình bày slide 4 (kết quả phân loại & bằng chứng) từ `ket-qua/present.pdf`, trả lời chất vấn cho 10 ca `#11–20`, chuẩn bị ≥ 1 câu hỏi có số liệu cho nhóm khác và nộp exit ticket 3 câu theo kênh của coach.

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm và cách kiểm:**
  - Đối chiếu số liệu tổng hợp T2/T3 từ `ket-qua/metrics_repro.md` và `ket-qua/slices.md` (`v1 → v2`: Recall `83,4% (5683/6816) → 79,8% (5438/6816)`, `-3,6` điểm %; IDSW `49 → 94`; riêng Class 5 giảm `84,5% (441/522) → 44,3% (231/522)`, `-40,2` điểm %) làm giả thuyết nền trước khi kiểm tra từng episode.
  - Chạy kiểm tra cục bộ (`python local/p2_triage_helper.py prepare` và `validate ket-qua/triage.json --aggregate-only`, giữ ngoài Git trong `local/`): xác nhận `ket-qua/sample40.json` khớp **40/40** đúng thứ tự với `triage_data.js`; `ket-qua/triage.json` đạt `PASS` (**40/40** có mã hợp lệ, **40/40** có chữ số, `0` ca ngoài mẫu/trùng/xung đột, cả 4 khối đều có ≥ 5 ca mang vết `PB:`).
  - Đối chiếu phân bố tổng hợp giữa **loại episode × nguyên nhân gốc** trên mẫu 40: `id` (16 ca) tách thành `MDL: 7`, `SNS: 5`, `LBL: 4`; `miss` (12 ca) gồm `SNS: 9`, `PRC: 2`, `MDL: 1`; `fp` (4 ca) gồm `LBL: 2`, `MDL: 1`, `PRC: 1`; `cls` (3 ca) gồm `LBL: 3`; `size` (5 ca) gồm `MDL: 5`.
  - *Ghi chú dùng công cụ hỗ trợ:* chỉ dùng AI (khi được phép) để viết script kiểm tra/trích bảng chạy cục bộ trên máy và biên tập báo cáo từ **số liệu tổng hợp**; không đưa `student_pack/`, ảnh BEV hay số liệu từng hộp lên công cụ AI bên ngoài. Kết quả kiểm định được đối chiếu trực tiếp bằng `evalkit`, script cục bộ và `error_triage.html`.
- **Điều đã học:** Không thể gán nguyên nhân gốc hàng loạt chỉ theo loại episode: ngay trong mẫu 40 của nhóm, `16` ca `id` trải đều qua 3 nguyên nhân (`MDL: 7`, `SNS: 5`, `LBL: 4`) và `12` ca `miss` phần lớn thuộc `SNS` (`9/12`) chứ không phải `MDL` (`1/12`). Kết hợp đối chiếu `v1` vs `v2`, số điểm LiDAR, khoảng đứt `ego = null`, kiểm tra BEV và phản biện chéo (`30/40` ca) giúp lập luận chặt chẽ và tránh kết luận cảm tính.
