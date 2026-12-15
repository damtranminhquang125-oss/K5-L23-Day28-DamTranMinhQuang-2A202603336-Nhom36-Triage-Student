# Tái lập số liệu — Nhóm 36 (`NHOM36`)

Phụ trách: **Đàm Trần Minh Quang** (`2A202603336`, P1 · Trưởng đánh giá).

Lệnh đã chạy:

```sh
python -m evalkit --metrics all --v1
python -m evalkit --metrics all
python -m evalkit --metrics all --v1 --iou 0.5
python -m evalkit --metrics all --iou 0.5
python -m evalkit --metrics all --v1 --consecutive-idsw
python -m evalkit --metrics all --consecutive-idsw
```

## Gộp 5 sequence

| Chỉ số | Bản | Đội mô hình công bố | Nhóm đo | Chênh lệch (Nhóm − Công bố) | Tử số / mẫu số | Giải thích chênh lệch / Cách đếm |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Recall | v1 | 83,4% | 83,4% | -0,00 điểm % | `5683/6816` | Khớp số công bố trong sai số làm tròn 1 chữ số thập phân (≤ 0,05 điểm %). |
| Recall | v2 | 79,8% | 79,8% | +0,00 điểm % | `5438/6816` | Khớp số công bố trong sai số làm tròn 1 chữ số thập phân (≤ 0,05 điểm %). |
| Precision | v1 | 96,8% | 96,8% | +0,00 điểm % | `5683/5869` | Khớp số công bố trong sai số làm tròn 1 chữ số thập phân (≤ 0,05 điểm %). |
| Precision | v2 | 95,9% | 95,9% | -0,00 điểm % | `5438/5673` | Khớp số công bố trong sai số làm tròn 1 chữ số thập phân (≤ 0,05 điểm %). |
| IDSW | v1 | 49 | 49 | 0 | `49` lần đổi | Trên mỗi track nhãn, đếm số lần `pred_id` của lần khớp hiện tại khác `pred_id` của lần khớp gần nhất trước đó (tính cả khi có frame gián đoạn không khớp). Khớp chính xác số công bố. |
| IDSW | v2 | 94 | 94 | 0 | `94` lần đổi | Trên mỗi track nhãn, đếm số lần `pred_id` của lần khớp hiện tại khác `pred_id` của lần khớp gần nhất trước đó (tính cả khi có frame gián đoạn không khớp). Khớp chính xác số công bố. |
| Frag | v1 | 207 | 207 | 0 | `207` đoạn đứt | Trên mỗi track nhãn có ít nhất một lần khớp, cộng `(số đoạn frame liên tiếp được khớp − 1)`. Khớp chính xác số công bố. |
| Frag | v2 | 225 | 225 | 0 | `225` đoạn đứt | Trên mỗi track nhãn có ít nhất một lần khớp, cộng `(số đoạn frame liên tiếp được khớp − 1)`. Khớp chính xác số công bố. |

Biến động v1 → v2 theo số nhóm tự đo: Recall **-3,6 điểm %** (`5683/6816` → `5438/6816`, -245 TP trên cùng tập nhãn); Precision **-1,0 điểm %** (`5683/5869` → `5438/5673`); IDSW **49 → 94** (+45); Frag **207 → 225** (+18).

## Theo sequence (v1)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall (TP/GT) | Precision (TP/Pred) | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sequence_01 | 1662 | 1450 | 1431 | 86,1% (1431/1662) | 98,7% (1431/1450) | 18 | 57 |
| sequence_02 | 1079 | 987 | 987 | 91,5% (987/1079) | 100,0% (987/987) | 0 | 26 |
| sequence_03 | 1155 | 1006 | 869 | 75,2% (869/1155) | 86,4% (869/1006) | 12 | 33 |
| sequence_04 | 1422 | 1125 | 1110 | 78,1% (1110/1422) | 98,7% (1110/1125) | 10 | 50 |
| sequence_05 | 1498 | 1301 | 1286 | 85,8% (1286/1498) | 98,8% (1286/1301) | 9 | 41 |
| **Gộp 5 sequence** | **6816** | **5869** | **5683** | **83,4% (5683/6816)** | **96,8% (5683/5869)** | **49** | **207** |

## Theo sequence (v2)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall (TP/GT) | Precision (TP/Pred) | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sequence_01 | 1662 | 1378 | 1350 | 81,2% (1350/1662) | 98,0% (1350/1378) | 25 | 62 |
| sequence_02 | 1079 | 941 | 931 | 86,3% (931/1079) | 98,9% (931/941) | 11 | 32 |
| sequence_03 | 1155 | 969 | 825 | 71,4% (825/1155) | 85,1% (825/969) | 22 | 34 |
| sequence_04 | 1422 | 1099 | 1071 | 75,3% (1071/1422) | 97,5% (1071/1099) | 20 | 54 |
| sequence_05 | 1498 | 1286 | 1261 | 84,2% (1261/1498) | 98,1% (1261/1286) | 16 | 43 |
| **Gộp 5 sequence** | **6816** | **5673** | **5438** | **79,8% (5438/6816)** | **95,9% (5438/5673)** | **94** | **225** |

## Giao thức đã kiểm & thử đổi từng yếu tố

- **Ngưỡng IoU BEV:** `>= 0,3` (bỏ qua `z` và `h`).
- **Cách khớp:** tham lam (greedy) từng frame — sắp cặp `(label, pred)` theo IoU giảm dần, nhận trước, hòa theo chỉ số dòng.
- **Có xét class không:** không (class-agnostic).
- **Cách gộp sequence:** gộp micro (cộng TP, GT, Pred của cả 5 sequence rồi mới chia; cộng thẳng IDSW và Frag).
- **Giao thức công bố (`iou_bev`):** 0.3
- **Giao thức công bố (`matching`):** greedy theo IoU giảm dần
- **Giao thức công bố (`class_agnostic`):** True
- **Giao thức công bố (`pooling`):** cộng tử số và mẫu số qua 5 sequence
- **Giao thức công bố (`id_switch`):** trên mỗi track nhãn, pred ID của lần khớp khác pred ID của lần khớp trước
- **Giao thức công bố (`fragmentation`):** số đoạn khớp liên tiếp trừ 1, cộng trên các track nhãn
- **Đối chiếu theo từng sequence:** mọi sequence `sequence_01`–`sequence_05` ở cả v1 và v2 đều khớp với `model_report.json` trong ngưỡng làm tròn 0,05 điểm % (IDSW và Frag khớp chính xác).

### Thử đổi đúng một yếu tố (so với baseline: IoU ≥ 0,3, class-agnostic, micro-pool, IDSW tính cả qua khoảng trống)

| Yếu tố thay đổi | Recall v1 | Recall v2 | Δ Recall (v2 − v1) | Precision v1 | Precision v2 | IDSW v1 → v2 | Frag v1 → v2 | Nhận xét |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Baseline** (`IoU ≥ 0,3`, micro, mọi IDSW) | 83,4% | 79,8% | -3,6 điểm % | 96,8% | 95,9% | 49 → 94 | 207 → 225 | Khớp công bố |
| Gộp **Macro** (trung bình cộng 5 seq) | 83,3% | 79,7% | -3,7 điểm % | 96,5% | 95,5% | 49 → 94 | 207 → 225 | Đổi cách gộp làm lệch tỷ lệ gộp nếu không cộng tử/mẫu số trước |
| Đếm **`--consecutive-idsw`** (chỉ frame liền kề) | 83,4% | 79,8% | -3,6 điểm % | 96,8% | 95,9% | 27 → 51 | 207 → 225 | Tách được IDSW xảy ra sau đoạn mất dấu (`43` ca v2 qua gap/miss) |
| Khớp **cùng class** (class-aware) | 83,1% | 78,9% | -4,2 điểm % | 96,5% | 94,8% | 29 → 78 | 207 → 223 | Độ sụt thêm so với class-agnostic phản ánh lỗi lệch class (`cls`) |

### Độ nhạy theo ngưỡng BEV IoU (`--iou`)

| Ngưỡng BEV IoU | Recall v1 (TP/GT) | Recall v2 (TP/GT) | Δ Recall (v2 − v1) | Precision v1 | Precision v2 | IDSW v1 → v2 | Frag v1 → v2 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0,1 | 83,7% (5704/6816) | 80,1% (5459/6816) | -3,6 điểm % | 97,2% | 96,2% | 51 → 96 | 204 → 222 |
| 0,3 | 83,4% (5683/6816) | 79,8% (5438/6816) | -3,6 điểm % | 96,8% | 95,9% | 49 → 94 | 207 → 225 |
| 0,5 | 82,1% (5598/6816) | 78,6% (5359/6816) | -3,5 điểm % | 95,4% | 94,5% | 48 → 92 | 221 → 233 |
| 0,7 | 70,3% (4792/6816) | 66,2% (4509/6816) | -4,2 điểm % | 81,6% | 79,5% | 47 → 87 | 345 → 329 |

Nhận xét độ nhạy ngưỡng IoU:
- Kết luận **Recall v2 thấp hơn v1** giữ nguyên ở mọi ngưỡng IoU đã thử (0,1; 0,3; 0,5; 0,7).
- Kết luận **IDSW v2 tăng mạnh so với v1** giữ nguyên ở mọi ngưỡng IoU đã thử.
- Chênh lệch giữa class-agnostic (`79,8%`) và class-aware (`78,9%`) ở v2 cho thấy có phần hộp đã khớp vị trí nhưng sai class (sẽ kiểm cụ thể trong lát `cls` và mẫu T4).

## Tóm tắt phát hiện T2

1. **Tái lập khớp hoàn toàn số công bố của đội mô hình:** Theo đúng giao thức mặc định của `evalkit` (`BEV IoU ≥ 0,3`, khớp tham lam bỏ qua class, gộp micro trên 5 sequence), nhóm tái lập `v1` đạt Recall `83,4% (5683/6816)`, Precision `96,8% (5683/5869)`, IDSW `49`, Frag `207`; `v2` đạt Recall `79,8% (5438/6816)`, Precision `95,9% (5438/5673)`, IDSW `94`, Frag `225` (chênh lệch v2 − v1: Recall `-3,6 điểm %` tương ứng `-245 TP`, Precision `-1,0 điểm %`, IDSW `+45`, Frag `+18`).
2. **Độ nhạy giao thức khi đổi từng yếu tố đơn lẻ (`single-factor`):**
   - **Ngưỡng IoU (`0,1 → 0,7`):** Kết luận Recall v2 thấp hơn v1 (`-3,5` đến `-4,2 điểm %`) và IDSW v2 tăng gấp đôi (`47–51 → 87–96`) giữ nguyên ở mọi ngưỡng.
   - **`--consecutive-idsw`:** Khi chỉ tính đổi ID ở các frame liên tiếp, IDSW giảm từ `49 → 27` (`v1`) và `94 → 51` (`v2`), tức gần một nửa số lần đổi ID (`22/49` ở v1 và `43/94` ở v2) đi kèm ít nhất 1 frame bị mất dấu (`miss`) trước đó; tuy vậy tỷ lệ tăng gần gấp đôi từ `v1` sang `v2` (`27 → 51`) vẫn giữ nguyên.
   - **Khớp theo class (`class-aware`):** `v1` chỉ giảm nhẹ từ `83,4% → 83,1%` (`-0,3 điểm %`), trong khi `v2` giảm từ `79,8% → 78,9%` (`-0,9 điểm %`), gợi ý có một lượng dự đoán ở `v2` khớp đúng vị trí BEV nhưng gán sai class.
3. **Bất thường theo từng sequence dẫn hướng cho T3–T4:**
   - `sequence_01` không có khoảng đứt `ego = null` sau frame đầu nhưng Recall vẫn giảm mạnh (`86,1% → 81,2%`) và IDSW tăng (`18 → 25`), bác bỏ giả thuyết quy toàn bộ suy giảm của `v2` cho khoảng đứt dữ liệu.
   - `sequence_02` tụt Recall `-5,2 điểm %` (`91,5% → 86,3%`) và phát sinh `11` IDSW (từ `0` ở `v1`).
   - `sequence_03` nổi lên là sequence bất thường kép: Recall thấp nhất (`75,2% → 71,4%`), IDSW tăng (`12 → 22`) và Precision thấp hẳn (`86,4%` ở v1; `85,1%` ở v2).

