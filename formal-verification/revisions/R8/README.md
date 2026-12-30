# Chạy lại R7–R8

Chạy tuần tự từ formal-verification bằng PowerShell 7. Giữ cả tệp untracked và cache đã ghim. R7 không phát hành riêng. R8 khóa cả NextProof.lean của R7. Script grade.py của R7 là bản phát triển, chưa có khóa proof riêng, không dùng để xác nhận kết quả.

~~~powershell
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$r='revisions/R8'
$tool='C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts'
$lock='96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e'
$spec='79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35'
py -3.12 -B $tool/spec_lock.py verify . $r/R8_LOCK.json --expected-digest $lock
if ($LASTEXITCODE) {throw 'lock'}
py -3.12 -B -u $r/grade.py $lock $spec
if ($LASTEXITCODE) {throw 'grade'}
py -3.12 -B $r/publish.py --preflight
if ($LASTEXITCODE) {throw 'preflight'}
$a='d404c77953ed892289c8ff3df6a83c111fc317bddf49f65665936b58c08c0e95'
$b='0ec9449ba5fbad73fc937c92d8c33cbb7489b067852ec3718db723a42b8ad22b'
py -3.12 -B $r/publish.py $a $b --check
if ($LASTEXITCODE) {throw 'registry'}
py -3.12 -B $tool/report_gate.py $r/registry.json $r/report.json
if ($LASTEXITCODE) {throw 'schema'}
~~~

Hai mã băm quyết định tương ứng với A/final.md và B/final.md. Chỉ grade.py chạy Lean.
Đọc [nhật ký](decision.tsv) và [lần chạy độc lập](B/replay.tsv). Để tái kiểm tra ngoài bảng lưu, so sánh 32 digest nguồn, 4 mã thoát, danh sách TYPED, 13 đối chứng sửa byte, hai đối chứng phụ thuộc tiên đề không được phép và dòng PASS cuối cùng. Combined.lean ghép nguyên các import rồi các thân tệp theo thứ tự Steps, Single, Shift, Audit cơ sở, Stability, Branches, Full, Next và Pair. SHA-256 trên Windows CRLF là a13ccd9f4bc3b514ed6a22ed884145c5c02795a45eaa3af20573966755cb1076. Dự án tạm mới dùng junction tới .lake/packages, tin cậy máy và dependency đã ghim. Không chạy lại các tệp queue hay replay cũ có PID cố định. Dùng bản sao tách riêng nếu cần ghi log mới.

Các cạnh trong đồ thị biểu thị phụ thuộc nội dung. C001 chứng minh công thức tích phân tổng quát trực tiếp, bao hàm đại số C031. C061 dùng chung pairBounds với C002 và gọi C039. Dòng C014 chỉ xét cận regret, giả thiết chuyển phân phối được theo dõi ở C043. Xem [R6](../R6/README.md) và [R5](../v9r27/README.md) cho các kiểm tra trước và số liệu.


