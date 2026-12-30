# SelectiveStream v9 · kiểm tra R5

Từ D:/projects/research-paper-2/formal-verification trong PowerShell 7. Chỉ chạy trên máy có các dependency đã ghim và junction .lake/packages hợp lệ. Giữ thư mục ngắn, tránh chạy Lean đồng thời. Các lệnh dưới in ra console để không thay bằng chứng đã lưu. Muốn lưu lần chạy khác hãy chuyển hướng vào thư mục mới.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:PYTHONUTF8='1'
$env:LEAN_NUM_THREADS='1'
$r='revisions/v9r27'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103'
py -3.12 -B $tool/spec_lock.py verify . $r/R5_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'R5 lock'}
py -3.12 -B $r/run.py check
if ($LASTEXITCODE) {throw 'baseline'}
py -3.12 -B -u $r/grade_R5.py $lock
if ($LASTEXITCODE) {throw 'R5 grade'}
py -3.12 -B $r/publish.py --preflight
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
~~~

Đối chiếu digest với A/final.md và B/final.md. Khóa ngoài bao gồm hai khóa con. Grader kiểm tra từng mục trong cả ba khóa, HEAD và diff tracked của dependency, sau đó tạo thư mục tạm cho lake build, các module Solution, các lệnh lake env lean trên audit, và đối chứng âm. Các module kiểm tra dùng example buộc đúng kiểu và #print axioms. Thư mục package cùng binary cache được tin cậy. Kiểm tra này không chạy sandbox hay kernel thứ hai. Mã thoát 0 của một lệnh Lean riêng lẻ không đủ. Kiểm tra danh sách TYPED, REJECT và dòng cuối. Bản ghi preflight dùng log chính đã lưu, không thay thế chạy lại.

## Kiểm tra số liệu và nguồn

~~~powershell
py -3.12 -B scripts/tables.py
py -3.12 -B scripts/metrics.py
py -3.12 -B $r/regression_R5.py
py -3.12 -B $r/lineage.py
py -3.12 -B $r/paired.py
py -3.12 -B $r/quadrature.py
Push-Location ../release/first-return-v9
py -3.12 -B ../../formal-verification/revisions/v9r27/B/statistics_R5.py
Pop-Location
~~~

Môi trường gồm Python 3.12, NumPy, SciPy, mpmath, PyMuPDF. Các lệnh sau chỉ yêu cầu tài liệu công khai từ URL có sẵn. Không gửi bản thảo hoặc dữ liệu. references.py dùng Crossref cho DOI. passages.py dựa trên danh sách trong abstracts.log đã lưu. Trạng thái mạng, HTML và hash trang động có thể đổi. field.py chỉ phân tích CSV khớp SHA-256. Xem từng nguồn vì mã thoát của script tải không bảo đảm tải đủ.

~~~powershell
py -3.12 -B $r/field.py
py -3.12 -B $r/references.py
py -3.12 -B $r/abstracts.py
py -3.12 -B $r/passages.py
~~~

Không chạy prepare, evaluate hay inference holdout. Xem [đối soát](EMPIRICAL.md) và [phạm vi cũ](../../EMPIRICAL_REPRODUCIBILITY.md). Các script khởi tạo như run.py không đối số, dev.py, publish.py không có --preflight, B/R5grade.ps1, watch.ps1 chỉ ghi lại quy trình đã thực hiện. Có tên tệp và PID gắn với phiên, không dùng lại để replay. Chỉ sử dụng grade_R5.py và regression_R5.py cho revision này. Đối chứng -O phải thoát 1 trước khi chấm. Lệnh lake comparator --paranoid đã thoát 1 vì Lake không biết tùy chọn.

## Hồ sơ kiểm tra

- [Baseline](baseline.log), [quy tắc](gates.txt), [spec](SPEC_LOCK.json), [bổ đề](PARTIAL_LOCK.json), [mã chấm và proof](R5_LOCK.json).
- [A0](A/A0.md), [B0](B/B0.md), [A1](A/A1.md), [B trước freeze](B/prefreeze.md), [A đối chiếu](A/cross.md), [B đối chiếu](B/cross.md). Cả hai reviewer dùng cùng dòng model, không thay thế cross-vendor.
- [Log chính](R5.log), [log B](B/R5-grade.log), [A cuối](A/final.md), [B cuối](B/final.md), [nhật ký](decision.tsv).
- [C005 và C006](ANALYSIS.md), [các nghĩa vụ khác](DAG_AUDIT.md), [phản ví dụ và đề xuất](CORRECTED_SPEC.md), [registry](CLAIM_TRACEABILITY.csv), [graph](dependencies.dot).

## Ngân sách và lỗi giữ lại

Từ reviews/repair_history.md tính bảo thủ bốn nhóm sửa trước đây gồm đại số C028–029, sửa phân tích, C039, C066. V2 sửa encoding trước khi viết proof C066, được lưu riêng. Không thể suy ra số lần gõ sửa từ decision.tsv. R5 là vòng sửa chung cuối. Không đặt lại ngân sách theo từng định lý.

before.log lỗi đọc BOM của CSV, baseline.log dùng utf-8-sig. base.log và lần song song đầu của B lỗi tài nguyên. stability.log và clean1.log gián đoạn, không có kết quả trọn vẹn. steps-dev.log ghi thất bại của ratio trước bước loại mẫu dương, không tính các kết quả thử. grade.py thiếu chặn -O và không chấm Steps. regression.py làm tròn xác suất đuôi thành 1. R5 ghi riêng tệp thay thế và không thay đổi spec. B/statistics_R5.py tính lại phân vị thay cho hằng số xấp xỉ. secondary.log dùng sai baseline ở mức nhiễu thấp, giữ để phân biệt với paired.log. watch.ps1 ghi đúng exit 0 nhưng PowerShell nền không tìm thấy Get-FileHash. Dòng R5-log-receipt bổ sung hash log bằng PowerShell 7, đã được A đối chiếu. Các dòng thiếu kết quả không được dùng để đóng claim.
## Phụ lục về nguồn và kiểm tra lưới

~~~powershell
py -3.12 -B $r/provenance.py
py -3.12 -B $r/extracts.py
~~~

provenance.py chỉ so sánh hash bản chụp cũ theo đường dẫn mà v9 khai báo, gồm v8-baseline-snapshot.json và nguồn archive ở first-return-v6 do review/package.py chỉ ra. Không dùng các bản này làm chuẩn phát biểu. Không giải nén vào cây nguồn. extracts.py kiểm tra 23 đoạn trích sau chuẩn hóa xuống dòng và so với danh sách .py thực trong ZIP. Dùng quadrature.py để kiểm tra stationarity trên 60 giá trị cut và giải độc lập phương trình tối ưu tại s của ví dụ đều. Ngưỡng so sánh là 10⁻⁸ như kiểm tra adaptive trong numerics.tex. Đây là phân tích hậu kiểm.

Tệp tmp8rwps1in và tmpu4g4hh2c ở thư mục cha của revisions là hai thư mục tạm của lượt chạy bị gián đoạn. Không dùng các bản sao trong đó làm bằng chứng. Chúng chứa junction tới cache .lake/packages.
