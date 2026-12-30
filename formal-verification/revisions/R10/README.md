# Kiểm tra R10 · C003, C004, C042, C063

Chạy từ formal-verification bằng Windows PowerShell 5.1. Python 3.12, Lean 4.19.0, dependency ghim theo lake-manifest.json, junction .lake/packages. Các bản ghi có PID cố định chỉ mô tả lần chạy cũ. Không chạy lại queue-clean.ps1 hoặc B/replay.ps1. Dùng các lệnh sau để kiểm tra mà giữ nguyên bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R10'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282'
$spec='4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de'
py -3.12 -B $tool/spec_lock.py verify . $r/R10_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='c61b31f02fb7ab1ab49e68a3ab7159f76f04c8495c3381eb35cb554e2d297650'
$b='c4cf7fbc6a73caa004dd8b3d31dbfe04b14ca766ccf0a612fbc4e90c9ba9e055'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

grade.py dựng dự án mới, kiểm tra đúng kiểu và axiom bắc cầu. Đối chiếu 38 nguồn, 4 mã thoát, 28 tên, 19 thử sửa byte, hai đối chứng tiên đề và dòng PASS cuối. Combined.lean ghép thêm RiskAudit sau [mười tệp của R9](../R9/README.md). SHA-256 Windows CRLF dự kiến 07313d5903374abb84a6a589020488c1636a6a3ca48271aaf5dd7d0723a951df. publish.py đọc log đã lưu và đối chiếu bảng. report_gate chỉ xác nhận cấu trúc. Tin cậy máy cục bộ, cache dependency và trình chấm. Không có sandbox hay kernel thứ hai. Đọc [lập luận](ANALYSIS.md) và hai quyết định theo đúng hash.
