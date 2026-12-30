# Kiểm tra R12 · C044

Chạy từ formal-verification bằng Windows PowerShell 5.1. Python 3.12, Lean 4.19.0, dependency ghim theo lake-manifest.json, junction .lake/packages. Các bản ghi có PID cố định chỉ mô tả lần chạy cũ. Không chạy lại queue-clean.ps1 hoặc B/replay.ps1. Dùng các lệnh sau để kiểm tra mà giữ nguyên bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R12'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca'
$spec='77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a'
py -3.12 -B $tool/spec_lock.py verify . $r/R12_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='2097987a61b9dad6634043a0c0e6c8068a8e261acf7e6152d483ffc37f6509e0'
$b='06da01262a42e738d00811b6ff49267c7f1efa97691ee2d999d88c312ab3b159'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

grade.py dựng dự án mới, kiểm tra đúng kiểu và axiom bắc cầu. Đối chiếu 43 nguồn, 4 mã thoát, 30 tên, 24 thử sửa byte, hai đối chứng tiên đề và dòng PASS cuối. Combined.lean ghép thêm OffsetAudit sau [12 tệp của R11](../R11/README.md). SHA-256 Windows CRLF dự kiến 1967173046f4801c92d71157d3c087185573a9ab01a99bf5887b0733c7af2685. publish.py đọc log đã lưu và đối chiếu bảng. report_gate chỉ xác nhận cấu trúc. Tin cậy máy cục bộ, cache dependency và trình chấm. Không có sandbox hay kernel thứ hai. Đọc [lập luận](ANALYSIS.md) và hai quyết định theo đúng hash.
