# Cắt lát và phân tích theo thời gian — Nhóm 36 (`NHOM36`)

Phụ trách: **Đàm Trần Minh Quang** (`2A202603336`, P1 · Trưởng đánh giá).

Baseline gộp 5 sequence: Recall v1 = **83,4% (5683/6816)**, Recall v2 = **79,8% (5438/6816)** (chênh lệch chung **-3,6 điểm %**). Mọi lát bên dưới lọc trên cùng tập hộp nhãn cho v1 và v2 (`lab_match >= 0`). Lát có mẫu số `< 30` được đánh dấu `*(ít mẫu)*`.

## Bảng cắt lát tổng hợp

| Nhóm | Lát | Định nghĩa | Recall v1 (a/b) | Recall v2 (a/b) | Δ (v2 − v1) | Nhận xét |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Khoảng cách | Khoảng cách 0–10 m | d = hypot(x, y) < 10 m | 92,3% (492/533) | 91,2% (486/533) | -1,1 điểm % | Giảm nhẹ (tốt ở cả 2 bản) |
| Khoảng cách | Khoảng cách 10–20 m | 10 m ≤ d < 20 m | 89,2% (1044/1171) | 80,8% (946/1171) | -8,4 điểm % | Sụt giảm mạnh từ v1 → v2 |
| Khoảng cách | Khoảng cách 20–30 m | 20 m ≤ d < 30 m | 84,8% (1077/1270) | 79,1% (1004/1270) | -5,7 điểm % | Giảm sâu hơn mức chung |
| Khoảng cách | Khoảng cách > 30 m | d ≥ 30 m | 79,9% (3070/3842) | 78,1% (3002/3842) | -1,8 điểm % | Giảm nhẹ hơn mức chung |
| Class | Class 1 | cls == 1 (hộp nhãn) | 82,8% (3808/4597) | 82,4% (3787/4597) | -0,5 điểm % | Gần như ổn định (nhưng IDSW 39→66) |
| Class | Class 2 | cls == 2 (hộp nhãn) | 91,0% (202/222) | 91,0% (202/222) | 0,0 điểm % | Ổn định Recall (0,0 điểm %) |
| Class | Class 3 | cls == 3 (hộp nhãn) | 80,6% (125/155) | 80,6% (125/155) | 0,0 điểm % | Ổn định Recall (kiểm size ở T4) |
| Class | Class 4 | cls == 4 (hộp nhãn) | 83,9% (1107/1320) | 82,8% (1093/1320) | -1,1 điểm % | Giảm nhẹ (nhưng IDSW 2→11) |
| Class | Class 5 | cls == 5 (hộp nhãn) | 84,5% (441/522) | 44,3% (231/522) | -40,2 điểm % | Sụt thảm khốc (85,7% tổng TP hụt) |
| Số điểm LiDAR | < 8 điểm LiDAR | support.csv (src=label): 0 ≤ n_points < 8 | 8,2% (73/888) | 8,0% (71/888) | -0,2 điểm % | Thấp ở cả v1 & v2 |
| Số điểm LiDAR (con) | ↳ 0 điểm LiDAR (hộp rỗng) | n_points == 0 (tập con của < 8) | 7,1% (46/649) | 6,9% (45/649) | -0,2 điểm % | Thấp ở cả v1 & v2 |
| Số điểm LiDAR (con) | ↳ 1–7 điểm LiDAR | 1 ≤ n_points < 8 (tập con của < 8) | 11,3% (27/239) | 10,9% (26/239) | -0,4 điểm % | Thấp ở cả v1 & v2 |
| Số điểm LiDAR | 8–40 điểm LiDAR | support.csv (src=label): 8 ≤ n_points ≤ 40 | 92,4% (2099/2272) | 88,0% (1999/2272) | -4,4 điểm % | Bám sát xu hướng chung |
| Số điểm LiDAR | > 40 điểm LiDAR | support.csv (src=label): n_points > 40 | 96,0% (3511/3656) | 92,1% (3368/3656) | -3,9 điểm % | Bám sát xu hướng chung |
| Vị trí sequence | Đầu sequence | 0 ≤ frame < n_frames // 3 | 88,0% (2427/2758) | 83,8% (2310/2758) | -4,2 điểm % | Bám sát xu hướng chung |
| Vị trí sequence | Giữa sequence | n_frames // 3 ≤ frame < 2·n_frames // 3 | 83,2% (1808/2174) | 79,2% (1722/2174) | -4,0 điểm % | Bám sát xu hướng chung |
| Vị trí sequence | Cuối sequence | frame ≥ 2·n_frames // 3 | 76,9% (1448/1884) | 74,6% (1406/1884) | -2,2 điểm % | Bám sát xu hướng chung |
| Khoảng đứt | Gần khoảng đứt dữ liệu (mọi seq) | |f − g| ≤ 1 hoặc |f − (g−1)| ≤ 1 với g ∈ gaps | 89,9% (968/1077) | 85,7% (923/1077) | -4,2 điểm % | Bám sát xu hướng chung |
| Khoảng đứt | Ngoài khoảng đứt (mọi seq) | các frame còn lại | 82,2% (4715/5739) | 78,7% (4515/5739) | -3,5 điểm % | Bám sát xu hướng chung |
| Khoảng đứt (con) | Gần khoảng đứt (chỉ seq 02–05 có gap) | trong các seq có ego=null, gần gap | 89,9% (968/1077) | 85,7% (923/1077) | -4,2 điểm % | Bám sát xu hướng chung |
| Khoảng đứt (con) | Ngoài khoảng đứt (chỉ seq 02–05 có gap) | trong các seq có ego=null, ngoài gap | 80,5% (3284/4077) | 77,6% (3165/4077) | -2,9 điểm % | Bám sát xu hướng chung |
| Khoảng đứt (con) | Ngay biên khoảng đứt (f = g−1 hoặc g) | 2 frame sát nhất hai bên điểm đứt | 93,2% (544/584) | 88,2% (515/584) | -5,0 điểm % | Bám sát xu hướng chung |
| Khoảng đứt (con) | Ngay sau khoảng đứt (f = g) | frame đầu tiên sau ego=null | 92,6% (263/284) | 89,1% (253/284) | -3,5 điểm % | Bám sát xu hướng chung |
| Tự chọn (tách MDL/SNS) | Gần & đủ điểm (d < 20 m, pts ≥ 20) | vật gần, LiDAR dày — lọc bỏ yếu tố cảm biến | 97,4% (1513/1553) | 91,0% (1414/1553) | -6,4 điểm % | Sụt giảm mạnh từ v1 → v2 |
| Tự chọn (tách MDL/SNS) | Gần & ít điểm (d < 20 m, pts < 8) | vật gần nhưng rất thưa điểm / bị che / hộp rỗng | 8,6% (12/140) | 7,1% (10/140) | -1,4 điểm % | Thấp ở cả v1 & v2 |
| Tự chọn (tách MDL/SNS) | Xa & đủ điểm (d ≥ 20 m, pts ≥ 20) | vật xa nhưng vẫn đủ điểm LiDAR | 93,6% (3087/3298) | 90,0% (2968/3298) | -3,6 điểm % | Bám sát xu hướng chung |
| Tự chọn (tách MDL/SNS) | Xa & ít điểm (d ≥ 20 m, pts < 8) | vật xa và thưa điểm LiDAR | 8,2% (61/748) | 8,2% (61/748) | 0,0 điểm % | Thấp ở cả v1 & v2 |

## Bảng số liệu theo class phục vụ T6 (Recall có trọng số & IDSW theo class)

Tổng cộng trên 5 class: v1 = `5683/6816`, v2 = `5438/6816` (khớp với tổng GT `6816`). IDSW được gán theo class trội của mỗi track nhãn để phục vụ mục báo cáo IDSW riêng ở T6.

| Class | Mẫu số (`n_gt`) | TP v1 | Recall v1 (a/b) | TP v2 | Recall v2 (a/b) | Δ (v2 − v1) | IDSW v1 → v2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Class 1 | 4597 | 3808 | 82,8% (3808/4597) | 3787 | 82,4% (3787/4597) | -0,5 điểm % | 39 → 66 |
| Class 2 | 222 | 202 | 91,0% (202/222) | 202 | 91,0% (202/222) | 0,0 điểm % | 8 → 10 |
| Class 3 | 155 | 125 | 80,6% (125/155) | 125 | 80,6% (125/155) | 0,0 điểm % | 0 → 0 |
| Class 4 | 1320 | 1107 | 83,9% (1107/1320) | 1093 | 82,8% (1093/1320) | -1,1 điểm % | 2 → 11 |
| Class 5 | 522 | 441 | 84,5% (441/522) | 231 | 44,3% (231/522) | -40,2 điểm % | 0 → 7 |

## Phân tích theo thời gian và khoảng đứt dữ liệu (episode & frame)

Đếm số episode lỗi của v1 và v2 trên từng sequence, cùng mật độ **track nhãn/dự đoán có sự kiện lỗi tại từng frame** ở vùng gần khoảng đứt (`|f − g| ≤ 1` hoặc `|f − (g−1)| ≤ 1`) so với các frame ngoài khoảng đứt:

| Sequence | Khoảng đứt (trước frame `g`) | Episode v1 | Episode v2 | Điểm đỉnh v2 (frame: số ep hoạt động / gần gap?) | Trung bình track lỗi/frame (v1: gần gap vs ngoài gap) | Trung bình track lỗi/frame (v2: gần gap vs ngoài gap) |
| --- | --- | ---: | ---: | --- | --- | --- |
| sequence_01 | không có | 175 | 210 | f54: 19 ep (thường), f48: 18 ep (thường), f50: 17 ep (thường) | — vs 5,40 | — vs 7,93 |
| sequence_02 | 28, 49, 52 | 75 | 119 | f10: 13 ep (thường), f6: 12 ep (thường), f9: 12 ep (thường) | 0,91 vs 1,67 | 1,27 vs 4,12 |
| sequence_03 | 5, 21 | 212 | 249 | f22: 67 ep (gần gap), f23: 52 ep (thường), f24: 35 ep (thường) | 11,00 vs 6,73 | 13,12 vs 8,19 |
| sequence_04 | 4, 7 | 173 | 217 | f23: 41 ep (thường), f21: 33 ep (thường), f24: 31 ep (thường) | 2,71 vs 6,26 | 5,29 vs 7,68 |
| sequence_05 | 3, 20, 26, 29, 36 | 171 | 214 | f45: 22 ep (thường), f46: 15 ep (thường), f8: 12 ep (thường) | 2,58 vs 5,24 | 4,53 vs 6,61 |

Tổng số episode của v2 trên 5 sequence: **1009** (miss: 724, fp: 94, id: 124, cls: 18, yaw: 13, size: 36).

## Lát nào suy giảm nhiều nhất từ v1 sang v2?

- **Class 5**: 84,5% (441/522) → 44,3% (231/522) (**-40,2 điểm %**).
- **Khoảng cách 10–20 m**: 89,2% (1044/1171) → 80,8% (946/1171) (**-8,4 điểm %**).
- **Gần & đủ điểm (d < 20 m, pts ≥ 20)**: 97,4% (1513/1553) → 91,0% (1414/1553) (**-6,4 điểm %**).
- **Khoảng cách 20–30 m**: 84,8% (1077/1270) → 79,1% (1004/1270) (**-5,7 điểm %**).

## Lát nào có recall thấp ở cả hai bản (khả năng không phải do lỗi riêng của v2)?

- **Xa & ít điểm (d ≥ 20 m, pts < 8)**: v1 = 8,2% (61/748), v2 = 8,2% (61/748) (Δ 0,0 điểm %).
- **< 8 điểm LiDAR**: v1 = 8,2% (73/888), v2 = 8,0% (71/888) (Δ -0,2 điểm %).
- **Gần & ít điểm (d < 20 m, pts < 8)**: v1 = 8,6% (12/140), v2 = 7,1% (10/140) (Δ -1,4 điểm %).
- **Cuối sequence**: v1 = 76,9% (1448/1884), v2 = 74,6% (1406/1884) (Δ -2,2 điểm %).

## Lát nào làm thay đổi bức tranh chung và lát nào không?

- **Lát làm đảo ngược/thay đổi hoàn toàn bức tranh chung — Class 5 (`-40,2 điểm %`) quyết định mức tụt Recall gộp:** Riêng Class 5 (`84,5% (441/522) → 44,3% (231/522)`) mất **`210 TP`**, chiếm tới **`85,7%` (`210/245`)** tổng số TP suy giảm toàn bộ tập đánh giá. Ngược lại, **4 lớp còn lại (`Class 1–4`) gộp chung đạt `83,3% (5242/6294)` ở v1 và `82,7% (5207/6294)` ở v2** (chỉ giảm `35 TP` tương ứng `-0,6 điểm %`). Như vậy suy giảm Recall gộp (`-3,6 điểm %`) **không** trải đều trên mọi loại vật thể mà tập trung cục bộ vào suy giảm phát hiện ở Class 5.
- **Lát bác bỏ nguyên nhân thuần cảm biến — `10–20 m` (`-8,4 điểm %`) & `Gần & đủ điểm` (`-6,4 điểm %`):** Khi lọc bỏ vùng xa và thưa điểm LiDAR, lát **`Gần & đủ điểm (d < 20 m, pts ≥ 20)`** vẫn tụt sâu từ `97,4% (1513/1553)` xuống `91,0% (1414/1553)` (mất `99 TP`, `-6,4 điểm %`), kéo các lát `10–20 m` (`-8,4 điểm %`) và `20–30 m` (`-5,7 điểm %`) xuống mạnh hơn nhiều so với vùng `> 30 m` (`-1,8 điểm %`). Điều này chứng minh `v2` có suy giảm chất lượng thực sự ở điều kiện quan sát thuận lợi (`MDL`), trái với giải thích rằng `v2` chỉ mất điểm ở vùng xa/thưa điểm.
- **Lát không thay đổi giữa v1 & v2 — vùng `< 8 điểm LiDAR` (`8,2% → 8,0%`) và ổn định phát hiện Class 2–3:** Ở vùng thiếu điểm (`< 8 điểm`), đặc biệt nhóm **`0 điểm LiDAR (hộp rỗng)`** (`7,1% (46/649)` ở v1 vs `6,9% (45/649)` ở v2) và `Xa & ít điểm` (`8,2% → 8,2%`), cả hai bản đều thấp tương đương nhau (gợi ý giới hạn cảm biến/che khuất hoặc hộp nhãn không có phản xạ LiDAR — `SNS`/`LBL`). Riêng `Class 2` (`91,0%`, `202/222`) và `Class 3` (`80,6%`, `125/155`) giữ nguyên Recall phát hiện (theo IoU ≥ 0,3 không xét class), song phần dưới T4 sẽ kiểm tiếp xem `Class 3` có bị sai kích thước/lỗi từng hộp bên trong ngưỡng IoU `0,3` hay không.
- **Độ lệch IDSW (`49 → 94`) đi khác lát Recall:** Tuy `Class 1` và `Class 4` giữ Recall gần như ổn định (`-0,5` và `-1,1 điểm %`), IDSW của chúng lại tăng mạnh (**Class 1: `39 → 66`, `+27`; Class 4: `2 → 11`, `+9`**; ngoài ra Class 2: `8 → 10`, Class 5: `0 → 7`). Điều này tách bạch **hai cơ chế suy giảm khác nhau trong `v2`**: (1) suy giảm phát hiện ở Class 5, và (2) mất ổn định gắn ID theo thời gian ở xe con/xe máy dù khung phát hiện vẫn tồn tại.
- **Phân tích vùng khoảng đứt dữ liệu (`ego = null`):**
  - `sequence_01` **không có** khoảng đứt sau frame đầu nhưng vẫn tụt mạnh Recall (`86,1% → 81,2%`) và tăng IDSW (`18 → 25`), với `210` episode ở `v2` (so với `175` ở `v1`, đỉnh ngoài gap ở `f54: 19 ep`, `f48: 18 ep`).
  - Trong 4 sequence có gap (`sequence_02`–`05`), mật độ track lỗi/frame ở vùng gần gap chỉ cao hơn ở `sequence_03` (`11,00 vs 6,73` ở v1; `13,12 vs 8,19` ở v2; đỉnh `f22: 67 ep` ngay sát gap `21` và kéo sang `f23: 52 ep`, `f24: 35 ep`).
  - Ngược lại, ở `sequence_02`, `sequence_04`, `sequence_05`, mật độ track lỗi/frame **ngoài gap** đều cao hơn vùng gần gap (`v2: 1,27 vs 4,12`; `5,29 vs 7,68`; `4,53 vs 6,61`), dù Recall gần gap vẫn tụt từ v1 → v2 (`89,9% → 85,7%`, `-4,2 điểm %`). Vì vậy khoảng đứt làm nhiễu cục bộ theo frame (đặc biệt ở `sequence_03`) nhưng **không phải** nguyên nhân chính gây suy giảm gộp của `v2`.

## Giả thuyết chuyển sang T4 (cho Nguyễn Quốc Hưng và cả nhóm)

1. **Kiểm tra `MDL` trên lát gần & đủ điểm và Class 1, 3, 4, 5:** Do `Gần & đủ điểm (d < 20 m, pts ≥ 20)` sụt `-6,4 điểm %` và `v1` ổn định hơn nhiều ở các lát đủ điểm/IDSW (`seq 02` 0→11 IDSW; `Class 1` 39→66; `Class 4` 2→11), ưu tiên đối chiếu trực tiếp `v1` vs `v2` trên `predictions_v1.csv` / `predictions.csv` và kiểm kích thước `Class 3` (xem khẳng định "ổn định hơn ở xe lớn" trong `model_report.json` có đúng hay không).
2. **Kiểm tra `SNS` vs `LBL` trên lát `< 8 điểm` (`0 điểm LiDAR`) và vùng tối cảm biến (`f` có `miss` hàng loạt cùng hướng):** Khi cả `v1` và `v2` đều `miss`/`id` trên nền `0` điểm LiDAR nhiều frame liên tiếp (như `sequence_03`, `sequence_04`), cần kiểm `support.csv` toàn cụm lân cận để tách vùng bị che/mất phản xạ cảm biến (`SNS`) khỏi hộp nhãn ma hoặc sai vị trí/trùng hộp (`LBL`).
3. **Kiểm tra `LBL` trên các ca `cls` và `id` trùng cả `v1` lẫn `v2`:** Rà soát kỹ `labels.csv` xem có hiện tượng trùng hộp nhãn cho 1 vật thể (`cls` trái ngược hoặc trùng tâm), đổi ID trong GT qua từng frame, hay nhãn xe con gán nhầm sang `cls=2` khiến cả `v1` và `v2` cùng lỗi.
4. **Kiểm tra `PRC` (giao thức khớp tham lam không xét class / ngưỡng `BEV IoU = 0,3`):** Với các ca `fp`/`cls`/`id` xuất hiện cạnh hộp trùng hoặc kích thước lệch sát ngưỡng `0,3`–`0,5`, kiểm xem mô hình hay quy ước khớp của `evalkit` đẩy đổi cặp.
