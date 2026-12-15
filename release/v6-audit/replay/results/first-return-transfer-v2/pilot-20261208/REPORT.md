# Pilot SelectiveStream ngày 08/12/2026

**Dừng chạy lớn cho cấu hình hiện tại.** Trên hai nguồn cosine, quy tắc nhớ dấu giảm MAE lần quay lại từ 3,962 xuống 3,312. Student được chưng cất giảm xuống 3,630. Cả hai có cận trên 95% của thiệt hại khi tải mới đến dưới +0,05. Student thua quy tắc ở cả ba seed. Phép thử chuyển sang dạng xung chưa được thực hiện.

## Kết quả trên 256 cặp dành riêng để đọc

Mỗi phương pháp dùng đúng một dự báo cho hai tương lai của mỗi thành viên. Mức nền là trung bình 12 quan sát bảo trì cuối. Hệ số và đối chứng chính được chọn trên 256 cặp khác. Các khoảng tin cậy bootstrap ghép cặp, phân tầng theo nguồn, có điều kiện trên ba checkpoint.

| Phương pháp | Hệ số | MAE tải cũ (ABA) | MAE tải mới (ABC) |
|---|---:|---:|---:|
| Nền chung | 0 | 3,962 | 3,177 |
| Nhớ dấu theo tag | 0,650 | 3,312 | 3,205 |
| Nhớ trung bình theo tag | 0,300 | 3,368 | 3,205 |
| Bộ lọc cosine | 0,175 | 3,386 | 3,211 |
| Student chưng cất | 0,200 | 3,630 | 3,206 |
| Student học trực tiếp | 0,150 | 3,644 | 3,201 |

Student trừ quy tắc dấu trên ABA là **+0,319 [0,272; 0,367]**. Trên ABC là **+0,001 [−0,011; +0,014]**. Cận trên ABC so với nền là +0,046 cho student và +0,042 cho quy tắc. Mục tiêu mở rộng đòi student **giảm** thêm ít nhất 0,05 MAE ABA so với đối chứng. Ba seed lần lượt **tăng** 0,310, 0,334 và 0,312. Khoảng ABC giữa hai phương pháp chưa chứng minh tương đương ở biên 0,01.

Ở 2.048 cặp với phương sai như trên nguồn, nửa độ rộng 95% dự kiến của phép so student–dấu là 0,017 ABA và 0,0046 ABC. Kết quả cho thấy lượt chạy lớn sẽ đo chính xác hơn một khác biệt đang nghiêng về quy tắc dấu trên hai nguồn này. Phương sai và thứ hạng trên kiểu tải mới còn chưa biết. [Giao thức đã lập trước](../../../study/first-return-transfer-v2/PILOT_PROTOCOL.md) · [Đủ điểm, khoảng và tiêu chí theo seed](metrics.json)

## Ý nghĩa đối với bài báo

Trên 256 cặp nguồn mới được biến đổi để hai thành viên cùng dấu nhưng khác biên độ, nhớ dấu hòa ở mọi cặp và nhận 50,0% điểm thứ tự, tính nửa điểm cho mỗi lần hòa. Nhớ trung bình đạt 98,0%, bộ lọc cosine 98,4%, student chưng cất 77,6% và student học trực tiếp 76,4%. Thứ tự được chấm theo biên độ hồi quy thật trong mô phỏng. Đây là bằng chứng để phân biệt nhớ dấu và nhớ độ lớn. Nó cũng giải thích vì sao một chỉ số thứ tự 100% trên các cặp trái dấu có thể đi cùng một quy tắc rất đơn giản.

Ở phép kiểm nhiễu trên hai nguồn, giữ nguyên quan sát đầu nhưng sinh nhiễu độc lập cho từng bước sau làm MAE của student chưng cất sau ba quan sát tăng từ 0,080 lên 0,144 trên ABA và từ 0,076 lên 0,145 trên ABC. Các phân tích cơ chế được thực hiện sau khi đã chốt dừng; chúng là phân tích phụ. [Kết quả cơ chế và thời gian CPU](mechanism/metrics.json)

Một triển khai giữ chính xác 12 quan sát bằng float64, tổng và chỉ số uint32 dùng 108 byte cho dự báo nền đã qua khởi động. Cộng hai tổng float64 theo tag thành 124 byte cho quy tắc dấu, hoặc thêm 196 byte trạng thái student thành 304 byte. Đây là kích thước dữ liệu tuần tự hóa dự kiến, không bao gồm trọng số và chi phí bộ đối tượng Python. Đo một luồng trên Ryzen 5 7535HS, một prefix, bảy lượt sau khởi động cho 1.260 bước; thời gian median/p95 được lưu trong tệp kết quả. Đồng hồ đo cập nhật trạng thái ở mỗi bước và đọc dự báo một lần ở bước cuối. Đầu vào GRU đã được mã hóa trước khi bấm giờ. Phép đo phục vụ mô tả triển khai hiện tại.

## Tái lập và chi phí

Một Tesla T4 huấn luyện một teacher LoRA dùng chung trong 200 bước và sáu student (KD/trực tiếp × ba seed) trong 12 epoch mỗi checkpoint. Toàn bộ runner mất 122,0 giây, trong đó fit teacher 56,0 giây và sinh dự báo teacher 39,7 giây. Trainer ghi FP16, BF16 và TF32 đều tắt. Mức huấn luyện này ngắn hơn 800 bước và 80 epoch ở nghiên cứu cũ. Các kết luận so phương pháp gắn với ngân sách pilot.

Số dư trước và sau mọi lần xin máy là 2.500,00 và 2.499,83 CU, giảm **0,17 CU** so với trần 50. Hai lần tạo phiên bằng CLI 0.8.0 trả lỗi 503. Lần dùng CLI 0.8.1 được cấp T4, tài khoản hiển thị 1,32 CU/giờ. Sau khi tắt, tài khoản báo 0 phiên và 0,00 CU/giờ. Chi phí là chênh lệch số dư tài khoản theo độ chính xác hiển thị. [Biên nhận chi phí](compute_receipt.json)

Bản xuất từ Colab có 17 tệp được đối chiếu SHA-256, sáu checkpoint student và adapter teacher. Đã xác minh 3.072 dòng ghép từ dự báo trước khi gắn nhãn, hai nhãn trên mỗi trong số 1.024 prefix và 1.152 seed cặp train/dev phân biệt. Tái sinh prefix và nhãn rồi chạy sáu checkpoint trên CPU cho độ lệch tối đa của từng thành phần dự báo dưới 0,000015 so với GPU. [Kiểm gói xuất](export-verification.json) · [Kiểm checkpoint](checkpoint-replay.json)

## Hướng tiếp theo

Định vị bài như một nghiên cứu chẩn đoán về thông tin lịch sử cần thiết ở lần dự báo đầu. Giữ kết quả thắng lookup cũ trong phạm vi từng kiểu tải và phép so trước đây. Phép so có chung mức nền chỉ ra rằng trên hai nguồn cosine, nhớ dấu đủ để thắng student ngắn ngân sách về MAE, còn nhớ trung bình theo tag giúp phân biệt cường độ khi hai tải cùng dấu. Một nghiên cứu mới có giá trị nếu kiểm được trên telemetry có tag và thông báo kết thúc bảo trì quan sát được trước dự báo, với nhiều dịch vụ hoặc deployment giữ riêng. Bằng chứng hiện có chưa đủ để dùng ngân sách mở rộng cho việc tăng seed hoặc chạy teacher dài hơn.
