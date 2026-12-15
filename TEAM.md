# Thành viên và phân công · Day 28

- Tên nhóm: **Nhóm 36**
- Mã nhóm dùng cho evalkit và giao diện: **`NHOM36`** (giữ nguyên đến lúc nộp; `python -m evalkit --sample NHOM36` và nút “Lấy mẫu 40 episode” trong `error_triage.html` phải ra cùng một mẫu)
- Số thành viên: 4 

| Họ và tên | MSSV | Vai trò | Phần việc phụ trách trọn gói |
| --- | --- | --- | --- |
| Đàm Trần Minh Quang | 2A202603336 | P1 · Trưởng đánh giá | Trọn **T2–T3**: chạy `evalkit`, tái lập số liệu, phân tích độ nhạy, cắt lát & thời gian; giữ `ket-qua/metrics_repro.md` và `ket-qua/slices.md` |
| Nguyễn Quốc Hưng | 2A202604038 | P2 · Trưởng phân loại | Dẫn **T4**: lấy mẫu 40 episode mã `NHOM36`, chia việc, phân loại 10 episode, tổng hợp và gửi mốc phút 90; giữ `ket-qua/triage.json` và `ket-qua/sample40.json` |
| Nguyễn Thế Anh | 2A202603242 | P3 · Trưởng sửa nhãn kiêm Điều phối (trưởng nhóm) | Trọn **T1 & T5** + Điều phối cả buổi: tạo repo Bước 0, giữ `TEAM.md`, giữ giờ, kiểm mốc và push 2 tag `fixes-d28`, `nop-d28`; sửa nhãn có bằng chứng LiDAR, giữ `ket-qua/fixes.csv` |
| Nguyễn Hoàng Nhân | 2A202603246 | P4 · Trưởng báo cáo | Trọn **T6**: tổng hợp báo cáo một trang (gồm recall có trọng số theo class), quyết định và 5 slide trình bày; giữ `report/team/group_report.md`, `ket-qua/decision.md`, `ket-qua/present.pdf` |
 
| Mã | Vai trò | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng đánh giá | T2–T3 (10–45′) | Chạy `evalkit`, giữ `ket-qua/metrics_repro.md` và `ket-qua/slices.md`; mọi số đều có tử số và mẫu số |
| P2 | Trưởng phân loại | T4 (45–90′) | Giữ `ket-qua/triage.json`, `ket-qua/sample40.json`; mỗi nguyên nhân gốc có bằng chứng bằng số |
| P3 | Trưởng sửa nhãn kiêm Điều phối | T5 (90–110′) + cả buổi | Giữ `ket-qua/fixes.csv`, mỗi thao tác sửa có bằng chứng LiDAR ghi kèm; giữ `TEAM.md`, giờ, kiểm mốc nộp và tag, quy tắc bảo mật dữ liệu |
| P4 | Trưởng báo cáo | T6 (110–135′) | Giữ `report/team/group_report.md`, `ket-qua/decision.md`, `ket-qua/present.pdf` |
 
## Phân công trọn gói theo từng chặng
 
### T1 · Khởi động (0–10′) → `TEAM.md`
- **Người phụ trách trọn gói:** Nguyễn Thế Anh (Điều phối)
- **Công việc:**
  - Trước buổi: tạo repo nhóm private theo Bước 0 trong `SUBMISSION.md`, cấp quyền **Write** cho 4 thành viên và quyền **Read** cho coach.
  - Phút 0–10: xác nhận cả nhóm đã clone repo và giải nén `student_pack/` vào gốc repo; chạy `python check_setup.py` bảo đảm in `"Sẵn sàng."`; chốt và commit `TEAM.md`.
 
### T2 · Tái lập số liệu (10–30′) → `ket-qua/metrics_repro.md`
- **Người phụ trách trọn gói:** Đàm Trần Minh Quang (P1 · Trưởng đánh giá)
- **Công việc:**
  - Chạy `python -m evalkit --metrics all --v1` và `python -m evalkit --metrics all`.
  - Lập bảng gộp 5 sequence (v1 và v2) so với số liệu công bố của đội mô hình (recall, precision kèm tử số/mẫu số; IDSW, Frag kèm cách đếm).
  - Lập bảng chi tiết theo từng sequence (`sequence_01`–`sequence_05`) cho cả v1 và v2.
  - Kiểm tra giao thức đo và giải thích chênh lệch (nếu có) bằng cách đổi đúng một yếu tố mỗi lần (`--iou 0.5`, `--consecutive-idsw`, gộp micro/macro); đánh giá mức nhạy của kết luận theo ngưỡng IoU.
 
### T3 · Cắt lát và phân tích theo thời gian (30–45′) → `ket-qua/slices.md`
- **Người phụ trách trọn gói:** Đàm Trần Minh Quang (P1 · Trưởng đánh giá)
- **Công việc:**
  - Cắt recall v1 và v2 theo tối thiểu 4 lát, mọi ô ghi rõ tỉ lệ và `a/b` (ghi chú nếu mẫu số < 30):
    1. Dải khoảng cách BEV (0–10 m, 10–20 m, 20–30 m, > 30 m).
    2. Theo từng class nhãn (`cls` 1–5) — số liệu này dùng trực tiếp cho mục Recall có trọng số ở T6.
    3. Theo số điểm LiDAR trong hộp nhãn (`support.csv`, `src=label`, ví dụ `< 8`, `8–40`, `> 40` điểm).
    4. Theo vị trí trong sequence (đầu / giữa / cuối) và gần khoảng đứt dữ liệu (`ego.json = null` ở `sequence_02`–`05`), kết hợp đọc bản đồ nhiệt (thẻ 2) xem có frame nhiều track cùng lỗi không.
  - Chỉ ra lát suy giảm mạnh nhất từ v1 → v2, lát thấp ở cả hai bản, và tóm tắt giả thuyết chuyển sang T4.
 
### T4 · Phân loại mẫu 40 episode (45–90′) → `ket-qua/triage.json`, `ket-qua/sample40.json`
- **Đầu mối:** Nguyễn Quốc Hưng (P2 · Trưởng phân loại). **Thực hiện:** cả 4 thành viên.
- **Chia mẫu** (theo thứ tự trong danh sách mẫu `NHOM36`) và **phản biện chéo** theo vòng:
 
| Thành viên | Tự phân loại (10 ca) | Phản biện ít nhất 5 ca của |
| --- | --- | --- |
| Đàm Trần Minh Quang | 1–10 | Nguyễn Quốc Hưng (11–20) |
| Nguyễn Quốc Hưng | 11–20 | Nguyễn Thế Anh (21–30) |
| Nguyễn Thế Anh | 21–30 | Nguyễn Hoàng Nhân (31–40) |
| Nguyễn Hoàng Nhân | 31–40 | Đàm Trần Minh Quang (1–10) |
 
- **Tiến trình:**
  - Phút 45–48: Hưng chạy `python -m evalkit --sample NHOM36` và nhập `NHOM36` vào `error_triage.html`, xác nhận hai danh sách khớp 40/40; cả nhóm thống nhất tiêu chí 4 mã.
  - Phút 48–70: mỗi người mở từng episode được giao (BEV, đồ thị số điểm LiDAR, bảng số liệu, đối chiếu v1 khi cần), gán `root_cause` ∈ `{LBL, MDL, SNS, PRC}` kèm `evidence` có ít nhất một con số và lập luận rõ. Không gán hàng loạt theo loại lỗi; ca chưa đủ chứng cứ ghi mã tạm + giả thuyết còn lại + phép đo phân biệt.
  - Phút 70–78: phản biện chéo. Ưu tiên ca còn phân vân và ca gán `LBL`, chưa đủ 5 thì lấy tiếp theo thứ tự. Người phản biện tự xem lại dữ liệu rồi ghi đồng ý / không đồng ý kèm lý do có số.
  - Phút 78–82: người gán và người phản biện chốt các ca bất đồng; chưa thống nhất được thì giữ mã tạm và ghi cả hai giả thuyết.
  - Phút 82–90: Hưng gom đủ 40 ca vào một bản `error_triage.html`, kiểm “Đã gán 40/40” và “có số 40/40”, xuất `ket-qua/triage.json` và `ket-qua/sample40.json`, gửi qua kênh coach thông báo, bàn giao danh sách track lỗi `LBL` cho Thế Anh làm T5.
- **Ghi vết phản biện:** thêm vào cuối `evidence` của ca đã xem, dạng `PB: <tên> – đồng ý` hoặc `PB: <tên> – đổi <mã cũ> → <mã mới>, vì …`.
 
### T5 · Sửa nhãn có bằng chứng (90–110′) → `ket-qua/fixes.csv` (nộp **một lần**, tag `fixes-d28`)
- **Người phụ trách trọn gói:** Nguyễn Thế Anh (P3 · Trưởng sửa nhãn kiêm Điều phối)
- **Công việc:**
  - Chọn các lỗi nhãn `LBL` có bằng chứng LiDAR rõ từ kết quả T4, nhập tối đa **30 thao tác** (`delete_label`, `set_size`, `set_yaw`, `set_class`, `merge`, `split`) ở thẻ 4 của `error_triage.html`. Mọi thao tác dựa trên điểm LiDAR, tuyệt đối không sửa cho khớp dự đoán v2.
  - Kiểm tra bảng từ trên xuống, sửa hết dòng báo lỗi, kiểm lại ID mới sau thao tác `split` / `merge`; xuất `ket-qua/fixes.csv`.
  - Ghi ngắn căn cứ LiDAR của từng thao tác (và các lỗi nhãn không sửa được bằng 6 thao tác) chuyển cho Nhân đưa vào `group_report.md`.
  - Phút 108–110: kiểm quyền đọc của coach, commit `ket-qua/fixes.csv` trên nhánh nộp, tạo và push tag `fixes-d28`, kiểm tag hiển thị trên GitHub.
 
### T6 · Báo cáo, quyết định và slide (110–135′) → `report/team/group_report.md`, `ket-qua/decision.md`, `ket-qua/present.pdf`
- **Người phụ trách trọn gói:** Nguyễn Hoàng Nhân (P4 · Trưởng báo cáo)
- **Công việc:**
  - Điền tại chỗ `report/team/group_report.md` (một trang): kết luận ngắn, suy giảm recall v1 → v2 và bảng đếm nguyên nhân trong mẫu (nêu rõ giới hạn khi quy phần suy giảm recall cho từng nguyên nhân), căn cứ sửa nhãn, bảng phát hiện (nguyên nhân gốc + bằng chứng có số + khuyến nghị + ưu tiên), mục **Recall có trọng số theo class** (nêu lý do chọn trọng số, cùng trọng số cho v1 và v2, tử số/mẫu số có trọng số, so với recall thường, báo IDSW riêng), và tóm tắt quyết định.
  - Viết `ket-qua/decision.md`: quyết định **Release / Hold / Rework** nhất quán với bằng chứng số liệu và kèm điều kiện rõ ràng.
  - Soạn trọn bộ 5 slide `ket-qua/present.pdf`: (1) giả thuyết & phương pháp; (2) số liệu tái lập; (3) các lát; (4) kết quả phân loại & bằng chứng; (5) quyết định & điều kiện. Không chèn ảnh chụp màn hình BEV hay dữ liệu VinFast.
  - Bàn giao trước phút 130 để Thế Anh rà `git status --short`, stage đúng danh sách tệp nộp, kiểm `git diff --cached --name-only`, commit, push tag `nop-d28` và `git push origin HEAD` trước phút 135.
 
### T7 · Trình bày, chất vấn và exit ticket (135–180′)
- **Trình bày (6′) & chất vấn (2′):**
  - Mỗi người trình bày đúng phần mình đã làm (Nhân: slide 1 & 5; Quang: slide 2 & 3; Hưng: slide 4, mỗi người trả lời chất vấn về 10 ca mình phân loại; Thế Anh: giữ giờ và trả lời chất vấn phần sửa nhãn/quy trình). Khi trả lời chất vấn luôn trích số liệu; “chưa kiểm” là câu trả lời hợp lệ nếu đúng sự thật.
- **Chất vấn nhóm khác:** mỗi thành viên chuẩn bị ít nhất 1 câu hỏi có trích số liệu từ bài nhóm bạn.
- **Exit ticket (phút 175–180):** từng thành viên tự làm 3 câu theo `templates/exit_ticket.md` và gửi qua kênh coach thông báo.
 
### Việc bắt buộc của từng cá nhân
- Sao chép (không di chuyển, giữ nguyên `templates/`) `templates/individual_report.md` thành tệp báo cáo cá nhân trong `report/team/` và hoàn thành trước phút 130:
  - `report/team/2A202603336_DamTranMinhQuang.md`
  - `report/team/2A202604038_NguyenQuocHung.md`
  - `report/team/2A202603242_NguyenTheAnh.md`
  - `report/team/2A202603246_NguyenHoangNhan.md`
- Làm và gửi exit ticket 3 câu (phút 175–180).
 
## Mốc kiểm của Điều phối (Nguyễn Thế Anh)
 
| Phút | Kiểm |
| --- | --- |
| Trước buổi | Repo nhóm private đã tạo theo Bước 0, 4 thành viên có quyền Write, coach có quyền Read |
| 10 | `TEAM.md` đủ tên, MSSV, mã nhóm `NHOM36`; `check_setup.py` in “Sẵn sàng.” |
| 30 | `ket-qua/metrics_repro.md` xong (Quang): v1/v2, gộp + theo sequence, tử số / mẫu số |
| 45 | `ket-qua/slices.md` xong (Quang): ≥ 4 lát, mỗi ô có `a/b` cho v1 và v2 |
| 90 | Mỗi người xong 10 ca và phản biện ≥ 5 ca của người khác; `ket-qua/triage.json` 40/40 có mã, 40/40 có số; `ket-qua/sample40.json` đã gửi kênh coach (Hưng) |
| Trước 110 | Coach đọc được repo |
| 110 | `ket-qua/fixes.csv` ≤ 30 dòng, không dòng lỗi, đã commit trên nhánh nộp, tag `fixes-d28` đã push và hiện trên GitHub (Thế Anh) |
| 135 | Đủ tệp T1–T6 + 4 báo cáo cá nhân, tag `nop-d28` + `git push origin HEAD` đã lên GitHub (Nhân + Thế Anh) |
| 180 | Đủ 4 exit ticket đã gửi qua kênh coach |
| Sau buổi | Cả 4 thành viên đã tự nộp URL repo nhóm lên LMS |
 
## Danh sách tệp nộp đối chiếu `SUBMISSION.md`
 
| Chặng | Tệp | Người giữ theo `SUBMISSION.md` | Người phụ trách trọn gói |
| --- | --- | --- | --- |
| T1 | `TEAM.md` | Điều phối | Nguyễn Thế Anh |
| T2 | `ket-qua/metrics_repro.md` | Trưởng đánh giá | Đàm Trần Minh Quang |
| T3 | `ket-qua/slices.md` | Trưởng đánh giá | Đàm Trần Minh Quang |
| T4 | `ket-qua/triage.json`, `ket-qua/sample40.json` | Trưởng phân loại | Nguyễn Quốc Hưng (đầu mối), cả nhóm cùng làm |
| T5 | `ket-qua/fixes.csv` | Trưởng sửa nhãn | Nguyễn Thế Anh |
| T6 | `report/team/group_report.md`, `ket-qua/decision.md`, `ket-qua/present.pdf` | Trưởng báo cáo | Nguyễn Hoàng Nhân |
| T6 | `report/team/<MSSV>_<HoTen>.md` (4 tệp) | Từng thành viên | Từng cá nhân tự viết |
| Nâng cao | `ket-qua/cvat_features.md`, `src/tinh-nang/` | Người thực hiện | Quang (A), Thế Anh (B) |
| Ngoài Git | `student_pack/`, ảnh chụp, nhãn đầu vào, bản xuất tạm | — | Không stage |
 
 
Điền tệp này trước phút 10. Dùng mã nhóm 2–24 ký tự gồm chữ in hoa không dấu, số, dấu - hoặc _. Giữ nguyên mã đến lúc nộp. Từng thành viên ghi phần đóng góp và điều đã học vào [mẫu báo cáo cá nhân](templates/individual_report.md).
 