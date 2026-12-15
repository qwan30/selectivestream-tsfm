# Kết quả nghiên cứu first-return

Trên **2.944 cặp cosine mô phỏng mới**, chính sách trung bình theo tag trở về mốc bảo trì sau bước kiểm rủi ro. Phép so chính vì vậy đo MAE của mốc bảo trì trừ MAE của quy tắc dấu. Mốc bảo trì có MAE **cao hơn 0,1217 trên ABA** (KTC 95% 0,1088–0,1341) và **thấp hơn 0,0277 trên ABC** (KTC 95% −0,0321 đến −0,0235). ABA là tình huống tải cũ quay lại. ABC là tình huống cùng tag được dùng với tải mới. Phép so trượt tiêu chí cải thiện đã khóa. Mỗi dự báo được phát trước khi biết tình huống nào xảy ra. [Giao thức](study/amplitude/PROTOCOL.md) · [Kết quả từng phương pháp và từng dạng cosine](results/amplitude-v1/metrics.json)

| Chính sách, điều kiện biên độ 0,1 hoặc 2 | MAE ABA | MAE ABC | Hệ số chọn → sử dụng | Cận trên 99% hại ABC trên tập kiểm |
|---|---:|---:|---:|---:|
| Mốc trung bình 12 điểm bảo trì cuối | 1,0700 | 2,9977 | 0 → 0 | — |
| Dấu | 0,9483 | 3,0254 | 0,590 → 0,590 | 0,03544 |
| Trung bình theo tag | 1,0700 | 2,9977 | 0,420 → 0 | 0,05482 |
| Bộ lọc cosine | 1,0700 | 2,9977 | 0,425 → 0 | 0,05996 |
| Student dài, trung bình loss qua 5 checkpoint | 1,0700 | 2,9977 | 0,445 → 0 | 0,05542 |

Ba phương pháp quy về mốc theo quy tắc dự phòng khi cận vượt 0,045. Bởi vậy phép so trên tập đánh giá đo tác động của các chính sách đã qua kiểm rủi ro. Giá trị thực nghiệm của độ lớn tại cùng mức hại vẫn là câu hỏi mở. Phép đối chứng ghép cặp cho thấy lợi ích ABA của quy tắc dấu so với mốc giảm 0,4683 khi đưa biên độ gần 0 vào (KTC 95% 0,4559–0,4812). Độ rộng nửa khoảng của so sánh chính là 0,0127 ABA và 0,0043 ABC, trong hai mục tiêu đã khóa 0,025 và 0,005. [Hệ số và cỡ mẫu](results/amplitude-v1/calibration.json)

Kết quả giải tích xét một nền và dấu đã biết, đích quay lại không nhiễu và tải mới độc lập đều trên [−6, 6]. Ở ngân sách hại 0,05, nếu mọi biên độ ít nhất bằng 2, độ dịch cố định theo dấu giảm MAE ABA 0,7746. Khi độ lớn là 0,1 hoặc 2 với xác suất bằng nhau, chính sách chỉ biết dấu đạt tối đa 0,1. Một chính sách biết độ lớn đạt 0,5954 tại đúng 0,05 hại. Hai kết quả đã được kiểm qua scorer trên CPU. [Kiểm số](results/amplitude-v1/theory.json)

Phần lý thuyết mở rộng sang tải mới độc lập có phân phối đối xứng liên tục. Khi biết biên độ cũ, có một quy tắc tối ưu cắt độ lớn hiệu chỉnh tại ngưỡng do ngân sách hại quyết định. Bài cũng nêu phương trình quyết định khi cần suy biên độ từ tiền tố nhiễu. Hai kết quả này là giải tích, với giả thiết riêng.

Hai phép thử đã đăng ký nằm trong thân bài. Kết quả fit riêng từng dạng tải, kiến trúc và lịch sử pilot nằm ở phụ lục. Trong phép so trên tải lớn, luật dấu giảm MAE ABA nhiều hơn student huấn luyện dài, đồng thời chịu hại ABC cao hơn. Hình hiển thị 324 điểm hiệu chỉnh và các điểm chấm đã khóa. Đối chứng 12 epoch chưa tách được tác động của chưng cất ở 80 epoch. Chi phí lưu trạng thái, trọng số và bộ đệm được báo riêng.

Kiểm tra metadata BizITObs tìm được **0 sự kiện và 0 deployment đủ điều kiện**. Các bảng KPI và cảnh báo thiếu thời điểm hệ thống nhận tín hiệu cùng nguồn nhãn tải cũ/mới. Hai log quy trình nghiệp vụ không có khóa ghép RobotShop. Phần thực nghiệm của bài giới hạn ở mô phỏng. [Kiểm tra dữ liệu vận hành](study/amplitude/field/README.md)

Bản bàn giao dùng template TMLR hiện có để tác giả duyệt. Mã băm dự báo được ghi trước khi sinh kết cục, và hồ sơ phản biện phương pháp gắn với giao thức đã khóa. Checkpoint nguồn, kết cục, script và số liệu đều đi cùng [PDF](paper/manuscript.pdf) và [hướng dẫn replay](REPLAY.md).
