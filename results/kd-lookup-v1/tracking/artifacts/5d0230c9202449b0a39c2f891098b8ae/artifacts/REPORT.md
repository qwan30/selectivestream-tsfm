# Bảng tra 0,10× thắng phép so trực tiếp trên dev mới

**Chọn bảng tra 0,10× cho họ dữ liệu tổng hợp hai ký ức hiện tại.** Khi chế độ cũ quay lại, MAE của bảng tra thấp hơn KD 0,475× trung bình **0,0341** (CI 95% ghép cặp **0,0228–0,0452**). Có 1.024 cặp dev mới, 2.048 lịch sử đầu vào và 4.096 target. Mỗi lịch sử dùng chung một dự báo cho cả hai tương lai.

| Phương pháp | MAE lần đầu chế độ cũ quay lại | MAE lần đầu gặp chế độ mới | Cận trên 95% của mức tăng lỗi chế độ mới so với KD gốc |
|---|---:|---:|---:|
| Ordinary KD gốc | 3,9965 | 3,0399 | Mốc so |
| KD + readout có dấu 0,475× | 3,6911 | 3,0569 | +0,0253 |
| Bảng tra 0,10× | **3,6570** | 3,0495 | +0,0215 |

So với KD gốc, bảng tra giảm MAE lần quay lại **0,3395** (CI 95% 0,3339–0,3453); KD có readout giảm **0,3054** (0,2924–0,3186). Cả hai đều cải thiện ở cả ba checkpoint và vượt mức giảm tối thiểu 0,20. Ở chế độ mới, bảng tra tăng lỗi trung bình 0,0096 (CI 95% −0,0016 đến +0,0215); KD có readout tăng 0,0170 (+0,0090 đến +0,0253). Cả hai cận trên đều dưới biên +0,05.

| Seed của KD | MAE của KD 0,475× trừ bảng tra, chế độ cũ | Cùng phép so, chế độ mới |
|---|---:|---:|
| 101 | +0,0283 | +0,0063 |
| 202 | +0,0684 | +0,0060 |
| 303 | +0,0057 | +0,0099 |

Ở chế độ mới, chênh lệch trực tiếp KD trừ bảng tra là +0,0074 (CI 95% −0,0046 đến +0,0191). Khoảng này bao gồm 0 nên thứ hạng ở endpoint phụ còn chưa rõ. Bảng tra dùng 32 byte trạng thái tuần tự đã tuần tự hóa, tận dụng dạng sóng, hai slot đã biết và cue của bộ sinh này. Ưu tiên bảng tra trong phạm vi đó. Dữ liệu này chưa xác lập thứ hạng khi cue bị nhiễu, dạng sóng đổi hoặc trên tải thực tế.

## Thiết kế và tái lập

Pipeline tái lập lựa chọn 0,10× trên 128 cặp dev đã xem và kiểm hash các checkpoint cùng readout đã khóa. Sau đó pipeline khóa protocol, mã nguồn, hệ số, seed và tiêu chí trước khi sinh cặp 105000–106023. Với từng cặp, lấy trung bình hiệu sai số qua hai thành viên và ba checkpoint rồi bootstrap cặp 10.000 lần. Bảng tra sinh một dự báo duy nhất cho mỗi prefix; ba seed chỉ biểu diễn biến thiên của KD. Khoảng tin cậy có điều kiện trên ba checkpoint cố định. [Protocol](../../study/KD_LOOKUP_PROTOCOL.md) · [Lock](lock.json) · [Toàn bộ số liệu](result.json)

Chấm lại từ dự báo đã lưu bằng Python trong môi trường pilot:

```powershell
.\.venv-pilot\Scripts\python.exe -m followup.kd_lookup verify results/kd-lookup-v1
```

Để tái chạy toàn bộ pipeline trong một thư mục mới, chạy lần lượt các stage `lock`, `evaluate`, `score`, `verify` với cùng đường dẫn đích. Lệnh `lock` yêu cầu đường dẫn mới. Tái chạy cùng seed kiểm tra tính tái lập; các cặp này đã thuộc lịch sử phát triển. [Biên nhận dự báo](receipt.json) · [Biên nhận chạy lại](replay_receipt.json)
