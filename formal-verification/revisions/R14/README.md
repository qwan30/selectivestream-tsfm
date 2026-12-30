# Kiểm tra R14 · C006 và C007

Chạy từ formal-verification bằng Windows PowerShell 5.1. Python 3.12, Lean 4.19.0, dependency ghim theo lake-manifest.json, junction .lake/packages. Các bản ghi có PID cố định chỉ mô tả lần chạy cũ. Không chạy lại queue-clean.ps1 hoặc B/replay.ps1. Dùng các lệnh sau để kiểm tra mà giữ nguyên bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R14'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7'
$spec='2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a'
py -3.12 -B $tool/spec_lock.py verify . $r/R14_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='121e81b364462d307e4ff9dcda608a2e74dfc42a86c8c20b839dc138ea897bee'
$b='0e06a9c616a4b48c004fc0b4c721b81602f28b5284b705cf6b72be86881f61a5'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

grade.py dựng dự án mới, kiểm tra đúng kiểu và axiom bắc cầu. Đối chiếu 48 nguồn, 4 mã thoát, 33 tên, 29 thử sửa byte, hai đối chứng tiên đề và dòng PASS cuối. Combined.lean ghép thêm LoadAudit và OptimalAudit sau [13 tệp của R12](../R12/README.md). SHA-256 Windows CRLF dự kiến 1643c501e47300947869f6855d4177974ce20f551abd9cf251849e991626b4a4. publish.py đọc log đã lưu và đối chiếu bảng. report_gate chỉ xác nhận cấu trúc. Tin cậy máy cục bộ, cache dependency và trình chấm. Không có sandbox hay kernel thứ hai. Đọc [lập luận](SUPPLEMENT.md) và hai quyết định theo đúng hash.

Khóa R14 bao gồm cả [đặc tả R13](../R13/SPEC_LOCK.json) và chứng minh C006. Xem [các lệnh thực nghiệm và kiểm tra hồi quy R5](../v9r27/README.md). Chỉ chạy trên bản sao khi lệnh tạo kết quả mới. Không chạy lại holdout. [Nhật ký chính](decision.tsv) và [nhật ký độc lập](B/replay.tsv) ghi các mã thoát và hash. Các log phát triển thất bại không dùng để công nhận kết quả. Hai ví dụ giả trong Bad.lean chỉ được tạo ở bản tạm để thử khả năng phát hiện tiên đề cấm.
