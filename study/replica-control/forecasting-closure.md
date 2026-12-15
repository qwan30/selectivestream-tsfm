# Khép hồ sơ SelectiveStream ngày 02/12/2026

**Đóng `confirmation-v1` ở trạng thái chưa chấm.** Tệp thiết kế đăng ký cả ba bộ theo thứ tự `two → one → robot`. Chỉ có một tệp dự báo. Không có cam kết chung cho ba bộ để mở nhãn theo giao thức. Kết quả chính của nhánh này vẫn là phép thử calibration của pilot. [Bản thảo chẩn đoán, 5 trang](forecasting/diagnostic.pdf) · [Biên nhận gồm hash và thời điểm](forecasting/closure-receipt.json)

## Phạm vi và chuỗi biên nhận

| Scope | Thiết kế | Hiện vật khi kiểm | Kết quả |
|---|---|---|---|
| two | 1.024 cặp, 2.048 prefix, 4.096 kết cục | `two.csv` có 2.048 dòng dữ liệu, 382.629 byte. SHA-256 hiện tại là `622c8d2a771850a6280058fb75a11dd9e4ad15c98e037b7b38d9252fdb960f4b`. | Chưa có hash dự báo được cam kết lúc chạy. Không có điểm xác nhận. |
| one | 96 cặp, 768 prefix, 960 kết cục | Có hash định danh đầu vào và nhãn trong manifest chuẩn bị, thiếu `one.csv`. | Chưa có kết quả chuyển họ dữ liệu. |
| robot | 91 prefix, 91 kết cục, một deployment | Có hash định danh đầu vào và nhãn trong manifest chuẩn bị, thiếu `robot.csv`. | Chưa có MAE trên RobotShop cho lần chạy này. |

AI reviewer ở phiên riêng, cùng nhà cung cấp, ghi nhận xác minh trước khi mở nhãn lúc 00:38:43,570 UTC ngày 02/12. Thiết kế được ghi lúc 00:39:01,352 UTC. Thời điểm sửa cuối của `two.csv` theo filesystem là 00:39:59,284 UTC. Công cụ kiểm freeze gốc xác minh được digest `1d47445f61f388520b1c579a0fa98d99692ff1825e64004467831331ec93a094`. Hai lần tính hash của `two.csv` trong phiên kiểm tra cho cùng kết quả. Dấu thời gian và hash hiện tại không xác lập được tính bất biến từ thời điểm suy luận. [Thiết kế](../../results/confirmation-v1/run/design.json) · [Review gốc](../../results/confirmation-v1/review.json)

Kiểm kê tiến trình Python trên Windows không thấy runner xác nhận hoặc worker tương ứng đang hoạt động. Thư mục run thiếu `commit.json`, `result.json` và `score_receipt.json`. Runner luôn bắt đầu `predict` từ scope đầu tiên, broker dùng chế độ tạo tệp độc quyền. Bắt đầu lại tại cùng đường dẫn sẽ đụng `two.csv`. Đổi đường dẫn, bỏ scope đầu hoặc ghi cam kết mới cho tệp cũ đều sai giao thức đã khóa. Giữ nguyên thư mục này. [Giao thức](../../confirmation/PROTOCOL.md) · [Runner](../../confirmation/run.py) · [Broker](../../confirmation/broker.py) · [Scorer](../../confirmation/scoring.py)

Trong phiên khép hồ sơ, agent chỉ đọc metadata của lần chạy, các digest có sẵn và tệp dự báo để lấy số dòng và hash. Agent không mở nội dung đầu vào hoặc nhãn được bảo vệ, không chạy lại inference hay scorer xác nhận. Không có biên nhận từng truy cập hoặc audit hệ điều hành đầy đủ để suy ra toàn bộ lịch sử đọc nhãn trước phiên này. Hash đầu vào và nhãn trong biên nhận bàn giao lấy từ thiết kế hoặc manifest đã đăng ký. [Biên nhận từng scope](forecasting/closure-receipt.json)

## Số liệu đưa vào bản thảo

| Phép đo | Bằng chứng và giới hạn |
|---|---|
| Pilot utility gate | 48 cặp calibration, ba checkpoint. Utility trừ KD cho MAE lần quay lại là +0,0460, CI 95% [+0,0314, +0,0606]. Quyết định đã đăng ký dừng mở rộng gate. [Pilot](../../results/pilot-v1/PILOT_REPORT.md) |
| Lookup và signed KD | Trên 1.024 cặp dev, signed KD trừ lookup là +0,0341. Dịch pha lịch sử ba bước trên cùng tập làm chênh lệch thành −0,0635. Replay sensitivity đọc dự báo dev đã lưu và xác nhận phép tính. [Đối chứng dev](../../results/kd-lookup-v1/REPORT.md) · [Kiểm độ nhạy](../../results/assumptions-dev/REPORT.md) |
| Bitbrains H/short | 240.000 điểm được đưa ra, 228.002 có nhãn hữu hạn và mẫu số hợp lệ. Chấm lại đúng MASE Naive 1,407856, Seasonal Naive 1,298512, Chronos-2 0,930959. Replay Chronos-2 tái tạo toàn bộ JSON điểm từ dự báo đã lưu. [Naive và Seasonal Naive](../../results/preparation/gift_replay.json) · [Chronos-2](../../results/benchmark-gift/Chronos-2.scores.json) |
| TiRex-2-Zeroshot | CSV bảng xếp hạng tại revision `1b520f911c24e3f45d990a6dc966fadab2ba475b` ghi `eval_metrics/MASE[0.5]` = 1,0672482531133942 cho cấu hình đó. Repo chỉ có CSV công bố. Thư mục kết quả thiếu dự báo, run receipt và điểm cục bộ TiRex. Bảng local/leaderboard bỏ dòng TiRex. [Manifest nguồn](../../manifests/sources.json) · [CSV công bố](../../references/gift/TiRex-2-Zeroshot.csv) |
| ETTh1 LULL | 359 cửa sổ H30 với 10.770 target và 179 cửa sổ H60 với 10.740 target. Kiểm lại hash, cấu hình, target và toàn bộ sáu dòng. Lệnh kiểm equality chính xác báo `Saved summary differs from rescore`. Chỉ ba giá trị MSE lệch một bước float64 (tối đa 5,56 × 10⁻¹⁷). Mọi giá trị hiển thị trong bảng khớp. Biên nhận ghi cả ba cặp giá trị. [Bảng gốc](../../results/benchmark-ett/summary.json) · [Biên nhận kiểm](forecasting/closure-receipt.json) |

## Dựng lại từ thư mục trống

Chạy từ thư mục gốc dự án bằng PowerShell. Trình dựng lấy các bảng từ kết quả đã lưu. Các bảng xác nhận có điểm chỉ được tạo khi có biên nhận chấm cùng hash kết quả và cam kết dự báo khớp.

```powershell
$build = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('rp2-forecasting-' + [guid]::NewGuid()))
Copy-Item -LiteralPath paper/manuscript.tex,paper/tmlr.sty,paper/fancyhdr.sty -Destination $build
uv run --no-project --python 3.12 --with matplotlib==3.10.8 python -B paper/build_tables.py --output $build
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:SOURCE_DATE_EPOCH = '1796169600'
tectonic --keep-logs (Join-Path $build 'manuscript.tex')
```

Tectonic tạo PDF 5 trang. Kiểm văn bản PDF thấy trạng thái chưa chấm cùng các số ở bảng công khai. Log không báo trích dẫn thiếu hay hộp tràn trang. Log có cảnh báo giãn dòng/trang tại phần tài liệu tham khảo và giới hạn nghiên cứu. [Mã tạo bảng](../../paper/build_tables.py) · [Nguồn bản thảo](../../paper/manuscript.tex) · [Log TeX](forecasting/tex-build.log)
