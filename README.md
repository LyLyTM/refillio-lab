# refillio-lab

Kiểm chứng số học chính xác (Fraction) các con số trong abstract của
**RefillIO** — *From Completions to Concurrency: Rethinking Host I/O for
High-Bandwidth Flash* (Yangyang Qian + 4 tác giả, arXiv:2612.44770, nộp
28/12/2026). Chỉ đọc abstract chính thức trên arXiv; repo này **không**
tái lập RefillIO, SPDK hay mô hình vòng kín HBF của bài báo. Mọi mô hình
đồ chơi đều ghi rõ là đồ chơi.

## Bối cảnh từ abstract

- High-bandwidth flash (HBF) cần độ đồng thời đọc cao; host chờ batch đầy
  khiến các read đã xong giữ buffer, làm thiếu read outstanding.
- RefillIO gắn mỗi CID với một buffer đã đăng ký, phát hành read thay thế
  ngay khi buffer được giải phóng, kèm ngân sách slot-time tách năng lực
  CPU khỏi thời gian chiếm buffer.
- Đánh giá: mô hình vòng kín 4 stack HBF, đo host 4 core, đọc 4 KiB, độ
  trễ trang giả định 2,5 µs, mục tiêu 486,4 GB/s (95% ngân sách media
  512 GB/s).
- Batch chọn theo huấn luyện: RefillIO 496,21 GB/s so với SPDK Raw chưa
  sửa 199,07 GB/s; batch 8 trang thì baseline fixed-slot đơn giản hơn cũng
  đạt mục tiêu.
- Hạ ngưỡng refill 128 → 8 trang (chi phí CPU/trang cố định): concurrency
  trung bình 382 → 946, băng thông mô hình +40,4%. Khi chi phí thông báo
  bằng 0 và 8/128 là cap work-conserving thay vì ngưỡng chờ, khoảng cách
  gần như biến mất.
- Độ trễ 20 µs: thêm buffer ít tác dụng (giới hạn song song của mảng);
  khi song song media tăng, host lại giới hạn: RefillIO 419,03 so với Raw
  201,39 GB/s ở cap 128.

Abstract không nêu: số buffer/CID, chi phí CPU tuyệt đối mỗi trang, băng
thông tuyệt đối ở hai ngưỡng 8/128, giá trị của baseline fixed-slot,
đơn vị của "cap 128", hay độ trễ đuôi.

## Phát hiện chính

1. **Headline 49621/19907 ≈ 2,4926x**, nhưng RefillIO chỉ vượt mục tiêu
   486,4 GB/s đúng 9,81 GB/s (+2,02%) và đạt 96,92% ngân sách media; Raw
   đạt 38,88% media (40,93% mục tiêu). Baseline fixed-slot với batch 8
   trang cũng đạt mục tiêu mà abstract không cho giá trị — nên ưu thế của
   RefillIO so với baseline đơn giản nhất **chưa được chứng minh** bởi
   abstract (baseline có thể ở bất cứ đâu ≥486,4, kể cả trên 496,21).
2. **Little's law**: mục tiêu 486,4 GB/s ở 4 KiB/2,5 µs cần 296,875 read
   outstanding (118,75 triệu IOPS); ở 20 µs cần 2.375 — gấp 8 lần. Cả hai
   mức concurrency báo cáo (382 và 946) đều đã vượt 296,875 (1,29x và
   3,19x), nên độ trễ hiệu dụng trong mô hình phải lớn hơn 2,5 µs thuần
   media — phần host/queueing nằm trong thời gian cư trú.
3. **Concurrency gấp 473/191 ≈ 2,476x nhưng băng thông chỉ 1,404x** ⇒ thời
   gian cư trú mỗi read hàm ý tăng 1,764x (+76,4%); độ co giãn
   ln(1,404)/ln(2,476) ≈ 0,374. Thêm concurrency mua băng thông với giá
   ngày càng đắt — đúng dấu hiệu nút thắt đang chuyển chỗ.
4. **Đồ chơi giữ-buffer không giải thích nổi delta**: nếu read xong bị giữ
   tới khi đủ ngưỡng T, số buffer bị giữ trung bình ~T/2, nên hạ ngưỡng
   128→8 chỉ giải phóng thêm đúng 60 concurrency bất kể tổng buffer. Delta
   quan sát là 564 = 9,4x con số đồ chơi — cơ chế thật phải khuếch đại qua
   hàng đợi dịch vụ CPU/batch, không chỉ là giữ buffer.
5. **Ngân sách CPU host**: 496,21 GB/s trên 4 core = 124,05 GB/s/core,
   tương đương 33,02 ns CPU cho mỗi trang 4 KiB mỗi core (mục tiêu:
   33,68 ns; Raw: 82,30 ns). Đây là mô hình dẫn từ đo host 4 core — mọi
   chi phí thông báo phát sinh đều ăn trực tiếp vào 33 ns này.
6. **Raw gần như không đổi giữa hai kịch bản** (199,07 → 201,39 GB/s,
   +1,17%) trong khi RefillIO giảm 15,55% (496,21 → 419,03, còn 86,15%
   mục tiêu): trần ~200 GB/s của Raw là trần host, không phải trần media.
7. **"Cap 128" không thể là cap concurrency**: nếu 128 giới hạn số read
   outstanding 4 KiB ở độ trễ 20 µs, băng thông tối đa chỉ 26,21 GB/s,
   xa dưới 419,03 GB/s đã báo. Cap phải là thứ khác (batch/thông báo) —
   abstract không định nghĩa đơn vị này.
8. Batch 128 trang = 512 KiB, batch 8 trang = 32 KiB; mỗi stack trong 4
   stack gánh 128 GB/s ngân sách media, RefillIO đạt 124,05 GB/s/stack.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 17 test
python3 benchmarks/run_benchmarks.py       # 7 bảng
```

Thư viện chuẩn thuần Python, không phụ thuộc ngoài.

## English summary

Exact-arithmetic census of the RefillIO abstract (arXiv:2612.44770):
496.21 vs 199.07 GB/s is 2.4926x, yet only +2.02% above the 486.4 GB/s
target, and a simpler fixed-slot baseline also meets the target at an
8-page batch, so superiority over the simple baseline is unproven from the
abstract. Concurrency rising 382→946 (2.476x) for +40.4% bandwidth implies
per-read residence time grows 1.764x (elasticity 0.374); a toy buffer-hold
model predicts only +60 concurrency from the 128→8 threshold cut, 9.4x
less than the observed +564. Raw's ~200 GB/s ceiling is host-bound
(+1.17% across scenarios), and "cap 128" cannot be a concurrency cap
(it would bound bandwidth at 26.21 GB/s at 20 µs).
