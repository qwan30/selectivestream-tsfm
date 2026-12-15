# Pilot RTX 4050 · 01/12/2026

Môi trường Windows riêng trong `.venv-pilot`, Python 3.12.10. Checkpoint `amazon/chronos-2` ở `models/chronos-2/29ec3766d36d6f73f0696f85560a422f50e8498c`. Có thể chạy lại từ thư mục gốc bằng PowerShell.

```powershell
$env:HF_HUB_OFFLINE='1'
.\.venv-pilot\Scripts\python.exe scripts/profile_chronos_dev.py --batch 16
.\.venv-pilot\Scripts\python.exe scripts/profile_gru_dev.py
```

Mỗi lần chạy tạo thư mục mới trong `results/hardware`. Các thư viện của môi trường thử GPU được ghim trong `requirements-pilot-windows.txt`. Để dựng lại môi trường Python trên Windows x64 với uv, dùng `uv venv --python 3.12 .venv-pilot` ở checkout mới rồi `uv pip install --python .venv-pilot/Scripts/python.exe -r requirements-pilot-windows.txt`. Sao chép checkpoint cùng revision ở trên; script kiểm SHA-256 trọng số trước khi chạy. Lịch sử dev có 95–243 quan sát; nhánh ngắn dùng 48 quan sát; cả hai có cùng tín hiệu B kết thúc. Không mở gold.

Lần đo có bộ lấy mẫu NVML nằm ở [biên nhận Chronos-2](../results/hardware/20261201T102135Z/report.json). 1.280 origin × hai context, dự báo một bước, batch 16, FP32. Tổng 11,17 giây sau warm-up; PyTorch cấp phát tối đa 487,7 MiB, tổng mức dùng toàn GPU cao nhất quan sát được 1.301,2 MiB qua 126 mẫu. Bao gồm tiến trình nền; đỉnh PyTorch và đỉnh toàn card đo bằng hai công cụ khác nhau. Thời gian nạp checkpoint từ ổ đĩa có cache, 0,73 giây, tách riêng thời gian import và tải qua mạng. Hai lần chạy cho cùng hash forecast. [Dự báo nguyên gốc](../results/hardware/20261201T102135Z/dev_forecasts.csv)

Phép đo [GRU đơn](../results/hardware/gru-20261201T100443Z/report.json) dùng 320 đích first_ABA, hidden size 64, seed 101, AdamW, batch 16. Đã chạy forward, backward và cập nhật trọng số. Ba epoch sau warm-up lần lượt mất 0,175 / 0,118 / 0,099 giây. Mức cấp phát tối đa 49,9 MiB. Đây chỉ là cấu hình thử phần cứng.
