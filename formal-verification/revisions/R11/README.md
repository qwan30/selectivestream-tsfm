# Kiểm tra R11 · C015

Chạy từ formal-verification bằng Windows PowerShell 5.1. Python 3.12, Lean 4.19.0, dependency ghim theo lake-manifest.json, junction .lake/packages. Các bản ghi có PID cố định chỉ mô tả lần chạy cũ. Không chạy lại queue-clean.ps1 hoặc B/replay.ps1. Dùng các lệnh sau để kiểm tra mà giữ nguyên bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R11'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5'
$spec='ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6'
py -3.12 -B $tool/spec_lock.py verify . $r/R11_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='9e817a5202189b3e8c3bd86fa90f6ef240c11b0559c1f94725009fa4ab0b4ed1'
$b='41787a25b56f318a84dd2dc4d29df58983a363346a3199b25c0ef866ff19a4ae'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

grade.py dựng dự án mới, kiểm tra đúng kiểu và axiom bắc cầu. Đối chiếu 40 nguồn, 4 mã thoát, 29 tên, 21 thử sửa byte, hai đối chứng tiên đề và dòng PASS cuối. Combined.lean ghép thêm QuantAudit sau [11 tệp của R10](../R10/README.md). SHA-256 Windows CRLF dự kiến 9e014322ea1494f763e61d431263272cba7153e53e88225bcc8628f0edbc12dc. publish.py đọc log đã lưu và đối chiếu bảng. report_gate chỉ xác nhận cấu trúc. Tin cậy máy cục bộ, cache dependency và trình chấm. Không có sandbox hay kernel thứ hai. Đọc [lập luận](ANALYSIS.md) và hai quyết định theo đúng hash.
