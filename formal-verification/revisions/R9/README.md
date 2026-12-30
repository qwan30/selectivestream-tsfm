# Kiểm tra R9 · C056

Chạy từ formal-verification bằng PowerShell 7. Python 3.12, Lean 4.19.0, dependency ghim theo lake-manifest.json, junction .lake/packages. Các bản ghi có PID cố định chỉ mô tả lần chạy cũ. Không chạy lại queue.ps1 hoặc B/replay.ps1. Dùng các lệnh sau để kiểm tra mà giữ nguyên bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R9'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='1cba9b56293256937343f253e02815aad1a83ba44e5659d0e015a5e0b66b6b5c'
$spec='2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38'
py -3.12 -B $tool/spec_lock.py verify . $r/R9_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='823b05ff4505d2da02e45a684b70ca03e787266e782290eab12be8ae34c07270'
$b='f9b3cc0249400b25529874019fa7293ff9ac9f0896296bb588d12c8f77355499'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

grade.py dựng dự án mới, kiểm tra đúng kiểu và axiom bắc cầu. Đối chiếu 35 nguồn, 4 mã thoát, 23 tên, 16 thử sửa byte, hai đối chứng tiên đề và dòng PASS cuối. Combined.lean ghép thêm LocalAudit sau [chín tệp của R8](../R8/README.md). SHA-256 Windows CRLF dự kiến ea2b5696785c3a0fa964b1b1da16384b73c88fddb228e4750591ae0fa894ceb8. publish.py đọc log đã lưu và đối chiếu bảng. report_gate chỉ xác nhận cấu trúc. Tin cậy máy cục bộ, cache dependency và trình chấm. Không có sandbox hay kernel thứ hai. Đọc [lập luận](ANALYSIS.md) và hai quyết định theo đúng hash.
