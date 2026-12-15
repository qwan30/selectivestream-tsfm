# Pilot SelectiveStream trên RTX 4050

Quyết định cần đưa ra là có đầu tư vào thí nghiệm chính về selective gate hay không. Đề xuất chạy trọn vòng dữ liệu → huấn luyện → dự báo → chấm → chấm lại trên laptop, chỉ dùng train_dev và calibration_val. Chi phí thuê GPU dự kiến cho vòng này là 0. Đây là kế hoạch, kết quả đã đo chỉ gồm profiling phần cứng, baseline dev và Chronos-2. [Biên nhận](PILOT_GPU.md)

## Ba mốc thực hiện

1. **Kiểm tra bài toán có đòi hỏi chọn ký ức.** Giữ họ một chế độ A để kiểm tra pipeline. Tạo thêm họ dev có hai chế độ cũ, mỗi chế độ có biên độ riêng. Bốc ngẫu nhiên chế độ quay lại và thứ tự xuất hiện. Cùng một dấu hiệu chỉ ra chế độ được gọi lại cho mọi phương pháp; dấu hiệu không chứa biên độ. So cửa sổ ngắn, bảng tra lưu hai ước lượng biên độ, và Chronos-2 dài/ngắn. Có cả đỉnh cao hơn và thấp hơn B để tách nhớ đúng khỏi việc đơn thuần nâng mọi dự báo. Trước khi huấn luyện, xác nhận trên dev rằng hai stream cùng B nhưng khác ký ức cho hai đáp án khác nhau và bảng tra khôi phục được khoảng cách đó.
2. **Đo riêng tác dụng của gate.** Dùng cùng dual-state GRU, dữ liệu, số tham số, dung lượng trạng thái và ngân sách tune. So bốn điều kiện: học trực tiếp, KD thông thường, KD thêm utility thật cho gate đọc và KD thêm utility xáo. Dùng seed 101 kiểm tra đường chạy; sau khi cố định cấu hình, chạy 101/202/303 và lưu toàn bộ dự báo. Chỉ dùng ground truth để tính utility lúc train và để chấm offline. Hoán đổi riêng slow state giữa hai stream, giữ nguyên fast state và cue; đo mức dự báo dịch về đích của bên cho state. Thử cùng phép đổi khi đang ở B.
3. **Ra quyết định trên calibration.** Metric chính là MAE tại dự báo đầu tiên khi chế độ cũ quay lại. Ghi riêng sai số trong B, sau ba quan sát của chế độ mới C, và độ lớn chênh lệch dự báo giữa hai thành viên. Lấy hiệu MAE từng cặp, trung bình qua seed trong cặp, bootstrap theo cặp. Trước khi đọc điểm calibration, ghi mức cải thiện có ý nghĩa và biên tăng sai số chấp nhận được ở B/C, dựa trên biến thiên dev và yêu cầu ứng dụng. Lưu CSV, hash, thời gian, byte state và chấm lại trong tiến trình sạch. Dùng nguồn thật công khai ở split phát triển để kiểm tra giao diện và chi phí; gold RobotShop và synthetic để dành cho nghiên cứu chính.

## Diễn giải

- **Đi tiếp** khi gate thật cải thiện có ý nghĩa thực tế so với ordinary KD và utility xáo, hướng cải thiện nhất quán qua seed, phép đổi state kéo dự báo về đúng bên và B/C đạt biên đã chọn. Xem đồng thời bảng tra: nếu gate đạt tương đương, chỉ mở rộng khi có lợi thế đo được trong điều kiện thực tế, chẳng hạn dấu hiệu nhận diện chế độ nhiễu.
- **Sửa giả thuyết** nếu lịch sử dài chỉ đẩy mọi dự báo cùng hướng, hoặc hiệu ứng còn nguyên khi xáo utility. Ưu tiên kiểm tra và sửa tín hiệu dạy trên dev, ghi nhận lần thay đổi.
- **Dừng mở rộng** nếu quy tắc đơn giản đã giải được bài và gate không đem lại lợi ích đo được. Nếu khoảng bất định còn rộng, kết luận chưa rõ, dùng phương sai pilot để tính số cặp độc lập cho lần xác nhận mới.

## Khi cân nhắc thuê GPU

Đo một run đại diện ở đúng độ dài chuỗi, batch và kiến trúc dự kiến. Ước tính tổng giờ từ thời gian một run × số cấu hình × số seed, cộng teacher cache, benchmark và lần tái lập. Chỉ thuê khi cấu hình cần thiết vẫn vượt VRAM ở batch khả thi hoặc tổng giờ vượt thời gian laptop có thể dành cho nghiên cứu. Colab phù hợp cho job ngắn, có checkpoint và resume; thuê máy GPU riêng theo giờ khi cần cấu hình cố định hay nhiều job dài. Đo cùng workload và so chi phí cho một run hoàn tất trước khi nhân rộng. [Điều kiện tài nguyên Colab](https://research.google.com/colaboratory/faq.html)
