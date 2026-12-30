# Phạm vi sáu chứng minh R7–R8

[Đặc tả R7](../R7/Next.lean) · [Proof R7](../R7/NextProof.lean) · [Đặc tả R8](Pair.lean) · [Proof R8](PairProof.lean)

|Dòng|Kết quả và giới hạn|
|---|---|
|C001|Tích phân trên hai nửa quanh d cho H=E D²/(2W). Dùng bình phương không âm để chặn E abs(D). Xét chênh lệch loss trong kỳ vọng để không đòi moment của A. Với W=6, bước theo dấu √(12h) đạt cận cho 0≤h≤1/3, gồm hai đầu. Tính độc lập của novel được mã hóa bằng tích phân đều bên trong.|
|C002|Kỳ vọng lặp dùng cùng hành động theo dấu ở hai độ lớn đồng xác suất. Đây là cách viết luật tích của độ lớn với dấu và nguồn ngẫu nhiên riêng theo giả thiết độc lập chung. Hai gain chính xác là 1/10 và (1/10+√1.19)/2 với cùng chi phí 1/20. Không suy độc lập chung từ độc lập từng cặp.|
|C014|C005 cung cấp điểm cắt và hai khoảng cách dương. Mô hình ghép thay đổi kết quả return ẩn, giữ nguyên bản đồ quan sát lịch sử và novel cho mọi cỡ mẫu. Xác suất chọn clip bằng nhau, hai regret theo kỳ vọng cho cận C027. Chỉ chọn giữa hai quy tắc cố định trước mẫu đánh giá mới độc lập. C043 về chuyển phân phối tách riêng.|
|C052|Dùng tuyến tính tích phân và C032 cho mục tiêu hỗn hợp với cùng xác suất p trên mọi prefix và một baseline chung. Bảo toàn thứ tự, hòa và mọi nghiệm cực tiểu, kể cả p=0. Không suy ra xác suất thực từ nhân tử.|
|C060|Mỗi cut j ở K là cut jr ở Kr. Quy ước tại biên thuộc ô bên phải, ô cuối kéo đến vô cực. Mọi hàm bước cũ giữ nguyên trên lưới mới, nên infimum không tăng nếu tập cũ khác rỗng và tập mới bị chặn dưới. Hàm chấm chung giữ dấu, anchor và budget. Không suy ra cải thiện nghiêm hoặc kết quả trên mẫu hữu hạn.|
|C061|Chi phí đều bằng năng lượng chia 12. Nếu M≥c hầu chắc chắn thì clip chỉ cần dấu. Ví dụ hai điểm có c=√1.19, thuộc trường hợp khác. Lấy trị tuyệt đối của hành động có dấu giữ nguyên chi phí và chỉ giảm loss. C039 cho tối ưu trước mọi đối thủ bị chặn, kể cả ngẫu nhiên, vượt đích hay không dùng hết ngân sách.|

R7 và R8 có khóa đặc tả độc lập trước khi viết proof, sau đó chấm chung cùng một bản khóa mã nguồn. Các log thử sai giữ lại để truy nguyên. Không dùng axiom báo lỗi từ các bản thử thất bại làm bằng chứng. Không chạy lại thí nghiệm vì thay đổi chỉ liên quan định lý.

