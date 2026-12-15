# Kiểm tra replay CPU

Kết quả B2 chính ở [headroom.tsv](../headroom.tsv). Với 12 owner đang phát triển, hai ngày và 18.981 request, bản FeMux dùng bộ chọn fit trên train đạt tổng RUM 1.627,98 trong giả định chính. Cận cho mức giảm khi biết trước tương lai là 49,99–54,03%. Quy tắc phân vị tốn thêm 14,86% RUM, cây tốn thêm 162,25%. Bảng ghi cả hai ngày, bốn môi trường và hai thành phần chi phí cho từng policy. [Kết quả các policy](runs/b2-cpu-001/policy-summary.tsv) · [Cận từng app](runs/b2-cpu-001/paired-bounds.tsv)

Mỗi ngày chấm bắt đầu với pool rỗng. Lịch sử các phút và ngày trước khởi tạo feature. Bản port FeMux dùng bộ định tuyến train của ba app, 57 block, 10 cụm và feature của block hoàn tất trước đó. Estimator đầu vào là số request nhân thời gian phục vụ ước tính từ ngày đã kết thúc. Bộ chấm chuẩn Figure 11, bản port này và số đo Knative có ý nghĩa riêng. [Giao thức CPU](B2_PILOT.md) · [Bộ định tuyến](../femux/b2-router-aligned.json)

Các bước sau chạy với Python trong môi trường FeMux của dự án. Ba lệnh đầu cần thư mục kết quả riêng khi tái sinh. Khi kiểm từ biên nhận sẵn có, dùng `cost_audit.py` và `switch_control.py` trực tiếp. Bộ tổng hợp nhận thêm chứng chỉ ở thư mục anh em `b2-prefix-001/bounds.tsv`. Gói đầy đủ của B2 kèm phân tích điều khiển lookup trực tiếp do nhánh đánh giá chính bổ sung.

```powershell
$py = 'study/replica-control/femux/.venv/Scripts/python.exe'
$r = 'study/replica-control/replay'
$trial = "$r/runs/b2-cpu-repeat"
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
& $py -B "$r/prepare_b2.py" labels $trial
& $py -B "$r/score_b2.py" $trial --calibrate
& $py -B "$r/prepare_b2.py" actions $trial
& $py -B "$r/score_b2.py" $trial
& $py -B "$r/cost_audit.py" $trial
& $py -B "$r/switch_control.py" $trial --nonconstant
& $py -B -m unittest discover -s $r -p test_engine.py -v
```

Trong kiểm tra chuyển forecaster, bộ điều khiển dựng lại quá trình Markov theo từng prefix, tính feature từ 504 phút cũ rồi tự chọn arm và dự báo. Trên 66 phút liên tiếp có một lần chuyển FFT sang Markov, 8 request và mục tiêu thay đổi giữa 0 và 1, mọi hành động, độ trễ và chi phí khớp hoàn toàn với tape đã lưu. Kết quả gồm 1 cold start và 22,993872 GB-giây. 672 quỹ đạo dev từ bảy policy cũng cho cùng đầu ra khi chấm lại toàn bộ từ NPZ đầu vào. [Kiểm chuyển arm](runs/b2-cpu-001/switch-control-nonconstant.json) · [Biên nhận chấm lại](runs/b2-cpu-001/audit.json)

Lượt tạo tape đầu tiên của router đã loại nhãn ngày 1 dùng bản fit trước khi chỉnh lại nhãn train của FFT. Trước khi chấm dev, phép đối chiếu xác nhận mọi trường dùng để suy luận đều giống bản đã căn đúng thời điểm, gồm danh sách feature, bộ chuẩn hóa, tâm cụm, nhãn arm và seed. Bộ chấm kiểm SHA-256 của hai phiên bản cùng các trường trên cho mọi app. Lần tái chạy mới lấy trực tiếp bản đã căn đúng. Việc chỉnh nhãn chỉ thay số chi phí train ở thử nghiệm này.

Tạo 1.333 nhãn snapshot trên CPU mất 2,48 giây sau khi nạp dữ liệu. Mỗi snapshot thử 4 hành động với rollout 15 phút. Chạy các kernel FeMux và phép đổi suffix cho 12 app mất 658,19 giây sau khi nạp dữ liệu. Hai lượt chấm lần lượt xử lý 3 app trong 3,77 giây và 9 app trong 17,07 giây, không gồm bước khởi tạo process/đọc NPZ. Lấy các số này cho đúng tập nhỏ, cấu hình một luồng số học, máy và tình trạng bộ nhớ của lượt chạy. [Biên nhận tài nguyên](runs/b2-cpu-001/cpu-resources.json)
