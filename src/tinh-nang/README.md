# Phần nâng cao · Cổng kiểm tra QA trước khi đóng job CVAT

- **Tệp mã:** `src/tinh-nang/cvat_preclose_qa.py` (chỉ dùng thư viện chuẩn Python, `numpy` và `evalkit` có sẵn).
- **Mục tiêu:** Hiện thực kiểm tra QA tự động trước khi khóa job CVAT — **độc lập hoàn toàn với dự đoán mô hình** (chỉ đọc `labels.csv`, `support.csv`, `ego.json`, `bev_points.json`/`.js`), bắt sớm lỗi lệch frame sau khoảng đứt, hộp trùng, hộp rỗng có tách `PRC`/`SNS`, sai/nhảy class, và tráo/đứt ID bù ego.
- **Bảo mật dữ liệu:** Mặc định chỉ in bảng tổng hợp (không in tọa độ từng hộp hay ảnh). Dùng `--details` khi chạy cục bộ để xem từng `seq / track / frame`.

## Cách chạy (≤ 5 dòng)

```sh
python src/tinh-nang/cvat_preclose_qa.py
python src/tinh-nang/cvat_preclose_qa.py --compare-fixes ket-qua/fixes.csv
python src/tinh-nang/cvat_preclose_qa.py --seq sequence_03
python src/tinh-nang/cvat_preclose_qa.py --details
```

## Kết quả đo trên 5 sequence (300 frame, 6.816 hộp nhãn)

- **Thời gian chạy:** `~0,7 s` cho toàn bộ 5 sequence (không dùng dự đoán `v1`/`v2`).
- **Lệch frame sau khoảng đứt (`PRC`):** phát hiện `1/12` khoảng đứt (`sequence_03`, `f22–f30` sau gap `f21`), tỉ lệ hộp nhãn có `≥ 1` điểm BEV tăng từ `30/118 (25,4%)` ở `d=0` lên `72/118 (61,0%)` ở `d=+1` (`+35,6 điểm %`); `0` cảnh báo giả ở `11` khoảng đứt còn lại.
- **Tách hộp `0` điểm (`649` hộp):** tách riêng `78` hộp lệch frame (`PRC`) và `312` hộp vùng mù sector (`SNS`, đúng `4` sequence `01, 03, 04, 05`, `0` ở `02`), cùng `107` hộp bị che/xa — thu gọn hàng đợi nghi hộp ma còn `152` hộp (`30` track), giảm `76,6%` so với rà toàn bộ `649` hộp `0` điểm.
- **Đối chiếu `ket-qua/fixes.csv` (30 thao tác xác nhận):**
  - Hộp ma (dòng 1–7): `7/7` track (`33/35` hộp; 2 frame vượt ngưỡng khoảng cách `40 m`).
  - Hộp trùng (dòng 8–16): `25/25` hộp (`33` cặp `BEV IoU > 0,5` toàn gói).
  - Sai/nhảy class (dòng 17–24): `8/8` track (`32` track cảnh báo toàn gói).
  - Tráo ID theo cặp (`split`): `2/2` điểm (toàn gói chỉ có `4` điểm = `2` cặp ở `sequence_01` và `sequence_05`).
  - Đứt ID gốc (`merge`): `2/2` cặp (`10` cặp ứng viên toàn gói).

## Giới hạn hiện tại

- Chỉ chạy dạng CLI trên cấu trúc thư mục `student_pack/` (chưa đóng gói thành plugin UI gắn trực tiếp vào máy chủ CVAT).
- Không phát hiện được **vật thể thật bị sót nhãn hoàn toàn** (như `04-fp-P20161-21`, `05-fp-P20128-12`) vì công cụ cố ý không dùng dự đoán mô hình và chưa có bước phân cụm điểm LiDAR ngoài hộp nhãn.
- Kiểm tra che khuất dùng hình chiếu góc phương vị 2D BEV (chưa xét chiều cao `z, h` 3D) và ngưỡng kích thước class đang cố định trong `CLASS_LEN_RANGE`, nên mọi cảnh báo vẫn cần người kiểm xác nhận trước khi sửa/xóa.
