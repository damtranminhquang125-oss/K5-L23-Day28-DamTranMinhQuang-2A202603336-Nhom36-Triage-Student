# Báo cáo gửi đội mô hình — Nhóm 36 (`NHOM36`)

## Kết luận ngắn (2 câu)

Nhóm tái lập khớp hoàn toàn số liệu công bố của đội mô hình (`Recall` giảm `83,4% → 79,8%`, `-3,6 điểm %`; `IDSW` tăng gấp đôi `49 → 94`) và bác bỏ giả thuyết quy toàn bộ suy giảm cho nhãn dữ liệu: riêng mô hình `v2` chiếm `14/40` episode mẫu (`35,0%`), gây sụt `40,2 điểm %` ở `Class 5` (`210/245 TP = 85,7%` tổng mức tụt recall), cắt ngắn `~37–42%` chiều dài xe lớn `Class 3`, và tráo ID ở các xe gần đủ điểm. Bên cạnh đó, hệ thống còn tồn tại lỗi nhãn thực (`9/40` episode mẫu, gồm hộp ma `0` điểm, hộp trùng, sai class, tráo/đứt track), điểm mù góc quét cảm biến (`14/40` episode mẫu), và lỗi quy trình lệch `+1` frame ở `sequence_03` đoạn `f22–30` (`3/40` episode mẫu) — do đó khuyến nghị **Rework** trước khi phát hành.

## Suy giảm recall và phân loại nguyên nhân

Recall gộp `v1 = 83,4% (5683/6816)`, `v2 = 79,8% (5438/6816)`. Chênh lệch = **`-3,6 điểm %`** (`-245 TP` trên cùng `6816` hộp nhãn; `Precision` `96,8% (5683/5869) → 95,9% (5438/5673)`; `IDSW` `49 → 94`; `Frag` `207 → 225`).

| Nguyên nhân | Số episode trong mẫu v2 | Tỉ lệ trên mẫu đã phân loại (`n = 40`) |
| --- | ---: | ---: |
| **MDL** (Mô hình v2) | 14 | 35,0% (14/40) |
| **SNS** (Cảm biến / vùng mù & che khuất) | 14 | 35,0% (14/40) |
| **LBL** (Nhãn dữ liệu) | 9 | 22,5% (9/40) |
| **PRC** (Quy trình / lệch frame sau gap) | 3 | 7,5% (3/40) |
| **Tổng mẫu số** | **40** | **100,0% (40/40)** |

**Giới hạn suy luận khi quy phần suy giảm recall cho từng nguyên nhân:** Mẫu `40` episode của `NHOM36` là mẫu phân tầng trên bản `v2` (ưu tiên tối đa `24` episode `id/cls/yaw/size`, sau đó `miss/fp` dài `≥ 3` frame trên tổng `1009` episode v2) nên chỉ mô tả phân bố nguyên nhân trong mẫu lỗi `v2`, **không** thể nhân thẳng tỉ lệ `14/40` để quy phần trăm điểm sụt recall `v1 → v2` (các lỗi `SNS` và `PRC` ảnh hưởng gần như đồng đều lên cả `v1` lẫn `v2`, ví dụ `sequence_03` `f22–30` lệch `+1` frame làm cả `v1` và `v2` cùng giảm mạnh từ `110/118` và `109/118` xuống còn `8/118`). Để định lượng chính xác phần suy giảm `v1 → v2` trên cùng tập hộp và frame, đối chiếu `slices.md` cho thấy `85,7%` (`210/245`) số TP bị mất đến từ riêng `Class 5` (`84,5% → 44,3%`), và trên lát điều kiện thuận lợi `d < 20 m, pts ≥ 20` recall vẫn tụt `-6,4 điểm %` (`97,4% → 91,0%`, `-99 TP`), khẳng định phần lớn suy giảm thuần `v1 → v2` thuộc về `MDL`.

## Căn cứ sửa nhãn (`ket-qua/fixes.csv`)

Nhóm thực hiện đúng **30/30** thao tác trong `ket-qua/fixes.csv` (`0` lỗi định dạng), hoàn toàn dựa trên bằng chứng LiDAR (`support.csv`, `bev_points.json`) và tính liên tục hình học/động học của nhãn (`labels.csv`, `ego.json`), **không** sửa cho khớp dự đoán `v2` và **không** xóa các track bị khuất hoặc nằm trong vùng mù cảm biến (`SNS`) hay đoạn lệch frame `sequence_03` (`PRC`):

- **Dòng 1–7 (`delete_label`, 7 track = 35 hộp ma):** Xóa các track 5 frame đứng riêng ở cự ly gần/trung bình (`17,4–29,9 m`), không bị che khuất và không nằm trong vùng mù sector nhưng có `0` điểm LiDAR trong `support.csv` và `0–1` điểm BEV trong vùng mở rộng `+0,5 m`.
- **Dòng 8–16 (`delete_label`, 9 đoạn = 25 hộp trùng):** Xóa các hộp nhãn chồng khít lên hộp nhãn khác cùng vật thể tại cùng frame với `BEV IoU = 0,72–0,995` (gồm các cụm trùng trong mẫu `T4` như `sequence_05` `L1490/L1459` và `sequence_01` `L1350/L1385/L1434`, giữ lại đoạn đúng của `L1385` và `L1434`).
- **Dòng 17–24 (`set_class`, 8 track = 74 hộp):** Sửa nhãn sai class dựa trên kích thước hình học & cụm điểm LiDAR: 3 xe con cỡ `4,19–4,44 × 1,69–1,80 × 1,40–1,58 m` bị gán nhầm `cls=2` về `cls=1`; 3 xe buýt/tải nặng cỡ `10,46–10,55 × 2,90–3,22 × 3,12–3,44 m` bị gán nhầm `cls=2` về `cls=3`; 2 track nhảy class giữa chừng (`sequence_01` `L1182` `12,49 m`, `sequence_03` `L1130` `4,02 m`).
- **Dòng 25–30 (`split` 2 + `merge` 4):** Tách và ghép lại cặp track `sequence_01` `L1324`/`L1329` bị tráo ID ở `f38` (bước nhảy bù ego `7,57 m` vs `3,6 m/frame`) về đúng quỹ đạo mượt (`#08`), và gộp 2 cặp track bị đứt ID giả trong `sequence_02` (`L1172+L1212` lệch `0,08 m`, `L1198+L1217` lệch `0,40 m`, `Δyaw ≤ 0,5°`).
- **Lỗi nhãn ngoài phạm vi 6 thao tác (không sửa trong `fixes.csv`):** Thiếu hoàn toàn hộp nhãn trên xe thật có `226–1.023` điểm LiDAR (như `04-fp-P20161-21`, `05-fp-P20128-12`, cần thao tác `add_label`), cặp tráo ID `sequence_05` `L1423/L1427` tại `f33` (`#06`), và các dao động kích thước/hướng đơn lẻ do hết hạn mức 30 thao tác. *(Chất lượng nhãn khôi phục trước/sau sẽ điền sau khi coach trả kết quả chấm.)*

## Phát hiện chính

| # | Nguyên nhân gốc | Bằng chứng (số) | Khuyến nghị | Ưu tiên |
| --- | --- | --- | --- | --- |
| 1 | **MDL** · Detector `v2` bỏ sót `Class 5` & thu ngắn `Class 3` | `Class 5` tụt `84,5% (441/522) → 44,3% (231/522)` (`-40,2 điểm %`, `210/245 TP` hụt); 5/5 episode `size` của `Class 3` trong mẫu (`#01,#07,#10,#23,#24`) bị `v2` cắt ngắn `36,8%–41,6%` dù có tới `32–714` điểm LiDAR (bác bỏ tuyên bố "ổn định hơn ở xe lớn"); `#31` phát sinh `fp` `0` điểm ở `8,5–18,5 m`. | Huấn luyện/cân chỉnh lại đầu ra `Class 5` và hồi quy kích thước `Class 3`; bổ sung kiểm thử hồi quy theo từng class trước phát hành. | **P0 (Cao nhất)** |
| 2 | **MDL** · Tracker `v2` mất ổn định ID | `IDSW` tăng `49 → 94` (`--consecutive-idsw`: `27 → 51`), tập trung `Class 1` (`39 → 66`) và `Class 4` (`2 → 11`); trong mẫu có `7` ca `MDL` `id` (`#03,#04,#09,#11,#12,#16,#18`) với `33–1598` điểm mà `v1` giữ nguyên ID còn `v2` tự đổi hoặc tráo giữa 2 xe song song (`IoU v1-v2 = 1,00`). | Kiểm tra lại ngưỡng liên kết/chi phí ghép track của tracker `v2` (so sánh trực tiếp với bộ tracker `v1`). | **P0 (Cao nhất)** |
| 3 | **PRC** · Lệch `+1` frame nhãn sau gap ở `sequence_03` | Ngay sau gap `f21` (`dt=2000 ms`), đoạn `f22–30` của `sequence_03` chỉ khớp `8/118` hộp ở `d=0`, nhưng khi dịch nhãn `+1` frame tỷ lệ khớp nhảy vọt lên `109/118` (`v2`) và `110/118` (`v1`), gây `3/40` ca `PRC` (`#32,#36,#38`, đỉnh `67` ep ở `f22`). | Kiểm tra pipeline đồng bộ timestamp–frame nhãn sau khoảng đứt dữ liệu (`ego=null`) và khóa kiểm tra tự động trước khi xuất gói. | **P1 (Cao)** |
| 4 | **SNS** · Mất góc quét LiDAR theo sector & che khuất | Các dải sector mù cục bộ (`0–6` điểm/sector vs trung vị `109–347`) xuất hiện ở `seq_01` (`f40–54`), `seq_03` (`f38–50`), `seq_04` (`f10–24`), `seq_05` (`f38–52`) và lát `< 8` điểm thấp đều ở `v1` (`8,2%`, `73/888`) lẫn `v2` (`8,0%`, `71/888`), chiếm `14/40` episode mẫu. | Tách vùng mù cảm biến khỏi chỉ số chấm mô hình và cảnh báo dữ liệu cảm biến lỗi đầu vào khi một sector mất điểm liên tiếp. | **P2 (Trung bình)** |
| 5 | **LBL** · Hộp ma, trùng hộp, sai class, sót nhãn | `9/40` episode mẫu (`#02,#06,#08,#13,#15,#20,#21,#39,#40`) và >134 hộp nhãn lỗi phát hiện qua LiDAR (hộp ma `0` điểm, trùng `IoU 0,72–0,995`, sai `cls=2` cho xe con/xe buýt, tráo ID, sót nhãn xe `226–1.023` điểm). | Áp dụng bộ kiểm tra trước khi đóng job CVAT (cảnh báo `0` điểm LiDAR không bị che, `IoU > 0,5` giữa 2 nhãn, class lệch cỡ, nhảy vị trí bất thường) và bổ sung nhãn thiếu. | **P1 (Cao)** |

## Recall có trọng số theo class

**Bộ trọng số dương chọn cho cả v1 và v2:** `w(Class 1 Ô tô con) = 1`, `w(Class 2 Xe tải nhẹ/Van) = 1`, `w(Class 3 Xe buýt/Tải lớn) = 1`, **`w(Class 4 Xe máy/Xe đạp) = 2`**, **`w(Class 5 Người đi bộ) = 2`**. **Lý do:** Nhóm đối tượng tham gia giao thông dễ tổn thương (`VRU`: người đi bộ `Class 5` cỡ `0,80×0,80 m` và xe hai bánh `Class 4` cỡ `2,30×0,80 m`) có rủi ro an toàn cao nhất khi bị bỏ sót, nên cần gán trọng số gấp đôi so với xe cơ giới bốn bánh (`Class 1–3`).

| Phiên bản | Tổng trọng số hộp nhãn đã khớp | Tổng trọng số mọi hộp nhãn | Recall có trọng số | Recall thường (để so sánh) |
| --- | ---: | ---: | ---: | ---: |
| **v1** | 7231 | 8658 | **83,5%** (`7231/8658`) | 83,4% (`5683/6816`) |
| **v2** | 6762 | 8658 | **78,1%** (`6762/8658`) | 79,8% (`5438/6816`) |
| **Chênh lệch (v2 − v1)** | **-469** | — | **-5,4 điểm %** | **-3,6 điểm %** |

**So sánh với recall thường & báo IDSW riêng:** Khi tính theo trọng số an toàn VRU, mức suy giảm `v1 → v2` nới rộng từ **`-3,6 điểm %`** thành **`-5,4 điểm %`** (mạnh gấp `1,5` lần), vì phần tụt mạnh nhất nằm ở `Class 5` có trọng số `2` (`84,5% → 44,3%`). **Báo cáo IDSW riêng:** tổng số lần đổi ID tăng từ **`49`** (`v1`) lên **`94`** (`v2`, `+45` lần đổi; nếu chỉ tính frame liền kề `--consecutive-idsw` tăng từ `27 → 51`), chủ yếu ở `Class 1` (`39 → 66`), `Class 4` (`2 → 11`), `Class 2` (`8 → 10`) và `Class 5` (`0 → 7`).

## Quyết định: **Rework** — điều kiện: Sửa lỗi `MDL` (`Class 5` recall, `Class 3` size, tracker `IDSW`) trên `v2` + đồng bộ lại đoạn `f22–30` `sequence_03` (`PRC`) + hoàn tất sửa/bổ sung nhãn (`LBL`) trước khi tái đánh giá phát hành.

Chi tiết theo từng đối tượng nằm trong [`ket-qua/decision.md`](../../ket-qua/decision.md). Phần nâng cao (đề xuất tính năng CVAT và công cụ QA chạy trước khi đóng job) nằm tại [`ket-qua/cvat_features.md`](../../ket-qua/cvat_features.md) và [`src/tinh-nang/cvat_preclose_qa.py`](../../src/tinh-nang/cvat_preclose_qa.py).

*Ghi chú kiểm chứng & công cụ AI:* Nếu có dùng công cụ AI trong quá trình làm bài (khi được coach cho phép), nhóm chỉ dùng trên số liệu tổng hợp để viết script kiểm tra cục bộ và rà soát biên tập; không tải `student_pack/`, ảnh BEV hay số liệu từng hộp lên công cụ AI bên ngoài. Mọi con số trong báo cáo đều được đối chiếu lại bằng `evalkit` và script cục bộ.
