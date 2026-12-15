# Đối chiếu bản SelectiveStream ngày 04/12/2026 và bản sửa trước pilot

Ngày kiểm 08/12/2026. Bản gốc có 13 trang và SHA-256 của PDF là 9168eacc70534a00383e674703ca7ee0abb4f0a60b8ab3e994ba3459d42a5f45. Bản sửa trước pilot có 14 trang và SHA-256 của PDF là 57f315af4b024b246e5b4743d6c7fe6f841ec7fd55f4ee83ff98f4238de1b88d. Hai bản đều kèm nguồn, hình và mã dựng bảng. [Bản gốc](original-paper-2026-12-04.zip) · [Bản sửa](corrected-before-transfer-pilot.zip) · [Biên nhận](audit.json)

| Nội dung | Đối chiếu và thay đổi |
|---|---|
| Hiệu quả của utility gate | Giữ kết quả âm 3,807 so với KD 3,761 trên 48 cặp calibration. Các con số khi ép mở gate là 0,040 và 0,739 trên tập development. Phân biệt triệt tiêu của hàm mất mát với quan sát từ ablation. [Pilot](../../../results/pilot-v1/PILOT_REPORT.md) |
| Giới hạn Bayes | Đặt d bằng độ lệch dự báo so với mốc nền. Với −6 < d < a và biên độ a dương, đạo hàm là −1/2 + d/12. Đạo hàm dương trên a, nên oracle không nhiễu tối ưu ở a. Lỗi ABC tăng trung bình 13/9 khi trị tuyệt đối biên độ đều trên [2,6]. Cách tính này xét riêng hàm mất mát theo nhãn. Trang kết quả phân biệt bài toán oracle với các lần fit KD hữu hạn. Với phép so lookup dưới phase jitter, CI đi qua 0 được báo là chưa phân giải chiều của chênh lệch. |
| Precision | Lock ghi Tesla T4 và Chronos Forecasting 2.3.2. Mã chạy nạp FP32, đặt TF32 thành false. Thư viện đặt BF16 mặc định khi compute capability major ≥ 8, còn T4 là 7.5. Thiếu log precision độc lập của trainer. Đã sửa abstract, phương pháp, bảng, hình và kết luận. Các biên nhận lịch sử giữ nội dung gốc. [Runner](../../../colab/run_colab_ultra_v1.py) · [Lock](../../../results/colab-ultra-v1/lock.json) |
| Calibration và sai số thống kê | Chọn hệ số lớn nhất đạt cận bootstrap từng điểm 99% trên lưới 80 giá trị, fallback 0,025 khi toàn bộ trượt. CI evaluation lấy mẫu lại 2.048 cặp sau khi lấy trung bình qua hai thành viên và 20 checkpoint. Mỗi shape dùng fit và hệ số riêng. Phép so là giữa hai hệ thống có dự báo nền khác nhau. [Runner](../../../colab/run_colab_ultra_v1.py) |
| Stride và bursty | Hiệu ABA của stride 4 so với stride 12 là −0,0915. Hai cấu hình có hệ số 0,175 và 0,150, chênh ABC so với local +0,039 và +0,029. Bản sửa trình bày chênh ABA ở hai điểm vận hành. Chi tiết số ở bảng 5 của bản sửa. [Kết quả gốc](../../../results/colab-ultra-v1/result.json) |
| Cách đọc bảng ngoài mô phỏng | ETTh1 và Bitbrains đo dự báo không cue. Đã bỏ RobotShop khỏi câu mô tả kết quả công khai trong abstract. Thiết kế confirmation-v1 đã đóng, chỉ có dự báo cho bộ hai ký ức và thiếu cam kết chung cùng biên nhận chấm. Không có điểm chuyển sang RobotShop. [Biên nhận đóng](../../replica-control/forecasting-closure.md) |
| Tái lập Ultra | Cả 11 SHA-256 trong biên nhận Colab khớp dữ liệu cục bộ. Lock ghi 240 hash checkpoint student. Trong các thư mục nghiên cứu cục bộ, 37 hash .pt khác nhau thuộc các lần chạy khác, không có hash nào trùng 240 mục này. Kho Ultra có bảng tổng hợp, chưa tìm thấy dự báo theo cặp của lần chạy đó. Phiên điều phối tìm trong các mục Drive truy cập được theo năm cụm colab_ultra_ckpt, SelectiveStream_Ultra_30TB, colab-ultra-v1, teacher_cache.json, lora_decoupled_s4 và không nhận kết quả khớp. Việc tìm theo tên có thể bỏ sót bản sao được đổi tên hoặc không có quyền truy cập. [Biên nhận tài nguyên](../../../results/colab-ultra-v1/colab_compute_receipt.json) |
| Phạm vi audit | Audit ngày 04/12 đối chiếu 74 số cho bản 11 trang. Lần kiểm này dựng lại các bảng với bộ sinh hiện tại và đọc văn bản trong từng PDF. Hai bản đều khớp 24 hàng kết quả student/lookup, 3 hàng teacher, 4 số TiRex và 4 phép đối chiếu trực tiếp ABA với số liệu đã lưu. Cỡ chữ nhỏ nhất là 7,173 pt. Log của lần dựng sạch không ghi lỗi tham chiếu, tràn hay thiếu hộp. Lần dựng có một thông báo môi trường Fontconfig về cấu hình mặc định. [Audit cũ](../../audit-2026-12-04/EXPERIMENT_AUDIT.md) · [Danh mục từng mục đã so](audit.json) |

## Kiểm lại

Từ thư mục gốc, chạy lệnh sau với Python 3.12 và PyMuPDF. Mã kiểm đọc hai bản chụp và bảng tổng hợp. Đầu ra là JSON có thể đối chiếu với biên nhận. Để dựng lại bản thảo từ nguồn, giải nén bản sửa vào thư mục paper trong một bản sao workspace tương ứng, chạy lệnh sinh bảng rồi Tectonic như dưới đây. Bản dựng đã lưu dùng Matplotlib 3.11.1.

~~~powershell
py -3.12 -B study/first-return-transfer-v2/historical-audit/verify.py
py -3.12 -B paper/build_tables.py
$env:SOURCE_DATE_EPOCH = '1796688000'
tectonic --keep-logs paper/manuscript.tex
~~~

Từ tập aggregate hiện có có thể dựng bảng và đối chiếu các phép so đã lưu. Việc tính lại chênh lệch từng cặp và bootstrap cần dự báo gốc hoặc mô hình để chạy lại. Các sửa đổi và kiểm tra ở đây do AI thực hiện, trước vòng phản biện độc lập của bản phát hành cuối.
