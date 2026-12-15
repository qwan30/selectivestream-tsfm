# SelectiveStream · dữ liệu và đánh giá

**Bản thảo hiện tại (11/12/2026).** Bản TMLR double-blind v4 bổ sung thí nghiệm CPU trên 16.384 cặp giữ kín. Clipping giảm 0,3399 MAE trên ABA. Cả hai quy tắc đạt trần hại ABC, còn kiểm định tương đương ±0,005 chưa đạt. [PDF](release/first-return-v4/paper/manuscript.pdf) · [Gói tái lập](release/selectivestream-first-return-v4-tmlr.zip) · [Nguồn Overleaf](release/selectivestream-first-return-v4-overleaf.zip)

[Kế hoạch tổng thể từ pilot đến bài báo](study/RESEARCH_PLAN.md) tổng hợp bằng chứng trên RTX 4050, các đối chứng và điều kiện chuyển sang nghiên cứu chính.

**So trực tiếp trên 1.024 cặp dev mới.** Bảng tra 0,10× giảm MAE lần quay lại thêm 0,0341 so với ordinary KD 0,475×. Cả hai đạt biên tăng lỗi 0,05 ở chế độ mới. [Báo cáo và quyết định](results/kd-lookup-v1/REPORT.md)

**Thử nghiệm tiếp trên 128 cặp dev mới.** Readout học độ dịch dự báo có dấu cải thiện MAE lần đầu quay lại. Với cùng readout, ordinary KD vẫn dẫn utility gate. [Chẩn đoán, kết quả và lệnh tái lập](results/gate-followup-v1/REPORT.md)

**Pilot hai chế độ đã hoàn tất.** Trên 48 cặp calibration và ba seed, MAE lần đầu quay lại là 3,8067 với utility gate, 3,7608 với ordinary KD và 0,1138 với bảng tra hai ký ức. Chênh lệch gate trừ KD là +0,0460 (CI 95% theo cặp từ +0,0314 đến +0,0606). Quy tắc đã khóa dẫn tới dừng mở rộng gate hiện tại. [Báo cáo pilot](results/pilot-v1/PILOT_REPORT.md) · [Chạy toàn bộ pipeline hoặc chấm lại từ CSV](study/PILOT_RUNBOOK.md)

Đợt chuẩn bị 01/12/2026 cung cấp dữ liệu, điểm tham chiếu, hai bộ golden và máy chấm. Các kết quả của đợt chuẩn bị gồm quy tắc xác định trên dev và phép tái lập GIFT. [Hợp đồng nghiên cứu](study/NEW_STUDY.md) · [Thiết kế benchmark và lần đánh giá cuối](study/EVALUATION.md)

| Thư mục | Nội dung |
|---|---|
| `data/public/` | ETTh1, ETTh2 CSV nguyên bản và cấu hình fastStorage/H của GIFT-Eval, gồm Arrow và metadata |
| `data/episodes/train_dev/`, `calibration_val/` | Lịch sử và đáp án tổng hợp, chia theo cặp chuỗi nguồn |
| `data/episodes/sealed_heldout/` | Golden tổng hợp và RobotShop, mỗi bộ có inputs.jsonl và targets.csv; khóa ở cấp quy trình |
| `data/sealed_heldout/robotshop/` | CSV gốc, chỉ cho công đoạn dựng bộ gold. Giữ cả họ RobotShop ngoài train/tune |
| `manifests/` | Nguồn tải, phiên bản, license, số byte, SHA-256 và danh mục kiểm tra snapshot đã dựng |
| `references/` | PDF, archive code của tác giả CEP/FSNet, config ETTh1, điểm GIFT gốc cùng giấy phép |
| `evaluation/`, `tests/` | Đọc prefix, chấm forecast, so ghép cặp, tái lập điểm GIFT và kiểm tra máy chấm |
| `results/preparation/` | Dự báo và biên nhận dev, điểm đối chiếu GIFT. Không có kết quả chạy mô hình trên gold |

## Chạy lại

Từ thư mục gốc, dùng Python 3.12.10. Phần GIFT dùng NumPy và PyArrow đúng phiên bản trong requirements-benchmark.txt. Các lệnh khác chỉ dùng thư viện chuẩn. Trên Linux thay `py -3.12` bằng `python3.12`.

```powershell
py -3.12 scripts/verify_data.py
py -3.12 -m scripts.replay_preparation
py -3.12 -m unittest discover -s tests
py -3.12 -m evaluation.check_gift
py -3.12 -m evaluation.dev_baselines results/local_dev
py -3.12 -m evaluation.score data/episodes/train_dev/synthetic/targets.csv results/local_dev/one_number.csv
py -3.12 -m evaluation.compare data/episodes/train_dev/synthetic/targets.csv results/local_dev/one_number.csv results/local_dev/last_value.csv
```

`scripts/verify_data.py --restore` tải lại nguồn bị thiếu từ revision đã khóa, kiểm SHA-256 trước khi đặt file. Để dựng bản sao độc lập của các episode, dùng `py -3.12 scripts/build_gold.py PATH_MOI`; đối chiếu file theo đường dẫn tương đối với `data/episodes`. Lưu ý các archive nguồn của bên thứ ba, dữ liệu công khai và giấy phép đi kèm khi đóng gói bài.

Khi model đã đóng băng, adapter cung cấp factory trả về hàm dự báo một prefix. Chạy bằng `py -3.12 -m evaluation.predict INPUTS OUTPUT MODULE:FACTORY`. Factory tạo state mới mỗi episode. Adapter chỉ nhận lịch sử và tín hiệu khả dụng, không nhận ID hay nhãn. Ở lần đánh giá thật, cấp cho job suy luận quyền đọc checkpoint và inputs, tách khỏi raw CSV, generator, labels và manifests chứa seed. Ghi dự báo vào thư mục run mới. Dùng `evaluation.score` trong job chấm riêng để đọc outputs bất biến; hash dự báo và hash đáp án nằm ngay trong kết quả. Giữ biên nhận cũ để đối chiếu sau này.

