# Kiểm tra lại R6

Dùng PowerShell 7 trong D:/projects/research-paper-2/formal-verification. Cần Python 3.12, Lean 4.19.0, Lake và cache dependency đúng lake-manifest.json. Các tệp untracked của các revision trước cũng là đầu vào. Giữ nguyên đường dẫn tương đối. Chạy tuần tự, không ghi đè bằng chứng.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R6'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989'
py -3.12 -B $tool/spec_lock.py verify . $r/R6_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='ad335a0bd9896aaaedea09ce821a63d74b82da8719e9c77287c8565a2346a6bb'
$b='3321d8670fa7c20f086d416018c23a6972ab8de53f1614e9951530bc38724900'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

So sánh digest bên ngoài trong báo cáo, kiểm tra nội dung quyết định của reviewer trước khi tin bảng. Chỉ lệnh grade chạy Lean. Preflight đọc log chính. Chế độ --check đối chiếu lại hai log và bảng đã xuất. report_gate chỉ kiểm tra cấu trúc. Không chạy lại execute.py freeze, replay.ps1 hay publish.py ở chế độ ghi vào bản lưu. replay.ps1 gắn với PID của lần chạy lịch sử.

Mỗi lượt grade tạo dự án mới, dựng module từ nguồn đã ghim và dùng junction tới .lake/packages. Tin cậy máy cục bộ, thư viện, cache và trình chấm. Kiểm tra đúng Prop đã khóa và #print axioms thay cho comparator --paranoid không có trên bản Lake này. Sáu thay đổi byte được phát hiện bằng hash. Hai đối chứng axiom bị loại khi đọc output. Đối chứng được tạo trong bản tạm. Log probe và d01–d05 là lịch sử thử nghiệm, chỉ d05 có đủ theorem trong tệp ghép. Chỉ dự án dựng sạch được tính. Trong decision.tsv, mục freeze đầu khớp lock.log (SPEC_LOCK), mục freeze tiếp theo khớp freeze.log (R6_LOCK).

[Hướng dẫn R5](../v9r27/README.md) cung cấp kiểm tra số liệu, phản ví dụ và provenance không đổi.

