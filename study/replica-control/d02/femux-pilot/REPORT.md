# FeMux và phân vị 60 phút trên Azure 2021

**Kết quả ngày 03/12/2026 ủng hộ khép pilot tại dev.** Phân vị 60 phút có RUM thấp hơn FeMux trên cả hai cửa sổ sáu giờ với cả ba lịch đến và cả hai mức startup. Có 0/4 phép so đảo hạng ở mức chính 808 ms và 0/4 ở mức 5.000 ms. Cổng đã đăng ký yêu cầu cùng một cách dựng lịch đảo hạng và qua kiểm tra ảnh hưởng ở cả hai ngày. Tập xác nhận tiếp tục đóng. Toàn bộ lượt chạy dùng CPU máy hiện tại. [Quyết định máy đọc được](run-001/decision.json) · [Bảng chênh lệch và ảnh hưởng](run-001/contrasts.tsv)

| Cửa sổ dev | Request | Startup | Δ theo thời điểm suy ra | Δ rải đều | Δ dồn giữa phút |
|---|---:|---:|---:|---:|---:|
| Ngày 2 | 35.956 | 808 ms | −558,66 | −592,60 | −594,26 |
| Ngày 3 | 9.410 | 808 ms | −618,20 | −656,77 | −644,73 |
| Ngày 2 | 35.956 | 5.000 ms | −540,67 | −574,65 | −592,06 |
| Ngày 3 | 9.410 | 5.000 ms | −642,71 | −661,51 | −643,79 |

Với startup 808 ms và thời điểm suy ra từ trace, phân vị tiết kiệm 7,94% RUM ở ngày 2 và 9,31% ở ngày 3 so với FeMux. Lịch dựng lại ảnh hưởng mạnh tới chi phí tuyệt đối. Riêng FeMux ngày 2, RUM tăng từ 7.031,75 lên 18.609,32 khi dồn request giữa phút. Tại cấu hình đó số cold start của FeMux tăng từ 1.020 lên 11.530, còn bên thắng vẫn là phân vị. Kết quả áp dụng cho 115 cặp thuộc 42 app, trên hai cửa sổ dev này. So với pilot B2 trên Azure 2019, bên thắng ở đây đã đổi. Hai pilot khác cả mẫu, thời kỳ và giả định bộ nhớ. [Tổng điểm và thành phần chi phí](run-001/totals.tsv) · [Phạm vi B2 trước đó](../../decision.md)

Kiểm tra bỏ từng ứng dụng cho thấy một ngoại lệ ở ngày 2. Khi bỏ app có ID bắt đầu bằng `734272c0`, ở 808 ms, Δ là +3,29 với lịch tham chiếu, −37,76 khi rải đều và −35,69 khi dồn giữa phút. Cùng phép bỏ app này cũng tạo đảo dấu ở 5.000 ms trong ngày 2. Tất cả 42 phép bỏ từng app ở ngày 3 vẫn giữ cùng bên thắng giữa lịch tham chiếu và mỗi lịch dựng lại. [Tất cả 336 phép bỏ một ứng dụng](run-001/leave-one-app-out.tsv)

## Dữ liệu và cách đọc điểm

Mỗi ngày dev đóng góp sáu giờ đầu tiên. Đơn vị điều khiển là một cặp (ứng dụng, hàm). Cả hai chính sách dùng số request theo phút và ước lượng thời lượng từ ngày trước. Mỗi chính sách có một chuỗi hành động dùng chung cho cả ba lịch đến. Bộ mô phỏng giữ nguyên thứ tự thời lượng bên trong từng phút, tính đến khi request cuối hoàn tất, rồi cộng chi phí các hàm lên ứng dụng và cửa sổ. Thời điểm bắt đầu tham chiếu được suy ra từ thời điểm kết thúc trừ thời lượng trong trace đã được Microsoft chỉnh timestamp. RUM, thời gian pod và cold start đều là kết quả mô phỏng. [Nguồn Azure 2021 và định nghĩa các trường](https://github.com/Azure/AzurePublicDataset/blob/77ed9f007086c68a9780a2091a1259523fef508d/AzureFunctionsInvocationTrace2021.md)

Đặt Δ = RUM của phân vị trừ RUM của FeMux. Số dương nghĩa là FeMux rẻ hơn. Với startup chính 808 ms, cùng một kiểu dựng lịch phải đảo dấu theo cùng chiều trong cả hai ngày. Mỗi ngày còn phải giữ hai dấu đó sau khi loại ứng dụng làm chênh lệch giữa hai lịch thay đổi nhiều nhất. Mức 5.000 ms chỉ đo độ nhạy. Mọi phép so được xét dấu trước khi làm tròn. FeMux ở đây là bản port B2 dùng bộ chọn được học trên train Azure 2019. Hai policy đều được giữ nguyên khi chuyển sang Azure 2021. [Giao thức](protocol.md) · [Mốc đăng ký](registration.json) · [Mã nguồn khóa trước khi chấm dev](dev-freeze.json)

## Phản ví dụ AI tìm được

Ở đầu phút, FeMux chọn 0 pod, phân vị chọn 2. Lịch sử gồm sáu phút gần đây có request dài 61 giây, đủ để phân vị 90% của 60 phút vượt 1. Phút cần chấm chỉ có một request dài 1 giây. Khi request đến ở giây 1, RUM của FeMux là 1,389804 và của phân vị là 1,193700. Khi đặt request ở giây 30, RUM của FeMux giảm còn 1,098902, còn phân vị vẫn là 1,193700. Với một request, cả hai cách dựng lại đều đặt request ở giây 30.

FeMux chịu một cold start ở cả hai lịch. Dời request muộn hơn làm pod khởi tạo theo nhu cầu của FeMux bớt 29 giây lãng phí trước khi kết thúc phút. Phân vị đã khởi tạo hai pod từ đầu phút, nên chi phí của nó giữ nguyên. Lịch sử, dấu từng phép so và phần chi phí đến từng pod-ms được lưu cùng ví dụ. [Phản ví dụ](witness.json) · [Kiểm tra độc lập thành phần chi phí](witness_test.py)

## Tái lập trên CPU

Một agent AI kiểm độc lập đã tính lại 24 tổng điểm, 8 phép so và 336 lần bỏ từng app từ thành phần chi phí của đủ 2.760 dòng. Agent đọc lại RAR, dựng lại ba lịch cho một hàm có 3.531 và 1.665 request trong hai cửa sổ, rồi chạy 24 tổ hợp qua cùng replay engine với các hành động đã lưu. Số cold start, thời gian bận, thời gian lãng phí, chi phí sau cửa sổ và số request hoàn tất đều khớp. Mười một kiểm thử mã, biên và phản ví dụ đều đạt. [Biên nhận kiểm độc lập](audit.json)

Lượt chính hoàn thành 2.760 episode trong 569,57 giây thực và 552,61 giây CPU của tiến trình Python. Peak working set của Python là 264,58 MiB. Đỉnh quan sát được của UnRAR là 534,63 MiB, đo riêng. Trace 305.388.316 byte được đọc qua pipe, ghi 0 byte CSV giải nén xuống đĩa. Ổ D còn khoảng 16,70 GiB lúc replay kết thúc. Chronology UTC trong biên nhận tương ứng giờ Việt Nam 00:21:18 khóa giao thức, 00:24:25 khóa mã và 00:24:52 bắt đầu lượt chấm dev. [Biên nhận tài nguyên, nguồn và hash](run-001/receipt.json)

Từ gốc dự án, dùng môi trường FeMux đã khóa và bản RAR D02 ghi trong hồ sơ gốc. Chọn thư mục đầu ra mới cho mỗi lần chạy. Các lệnh bên dưới chỉ đọc trace công khai D02, bộ chọn B2, mã và các tệp đối chiếu.

```powershell
$trial = 'study/replica-control/d02/femux-pilot'
$py = 'study/replica-control/femux/.venv/Scripts/python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONHASHSEED = '0'
$env:PYTHONWARNINGS = 'ignore'
$freeze = Get-Content -Raw "$trial/dev-freeze.json" | ConvertFrom-Json
foreach ($entry in $freeze.source_sha256.psobject.Properties) {
    if ((Get-FileHash -LiteralPath "$trial/$($entry.Name)").Hash.ToLowerInvariant() -ne $entry.Value) {
        throw "Sai ma bam $($entry.Name)"
    }
}
$out = "$trial/repeat-$([guid]::NewGuid())"
& $py -B "$trial/test_pilot.py"
& $py -B "$trial/test_verdict.py"
& $py -B "$trial/witness_test.py"
& $py -B "$trial/witness.py" "$out-witness.json"
& $py -B "$trial/run.py" $out
& $py -B "$trial/verdict.py" $out
```
