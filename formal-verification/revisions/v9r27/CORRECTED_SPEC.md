# Các đề xuất độc lập với chuẩn v9

## C033

Giữ nguyên REFUTED cho phát biểu bao hàm phổ quát. Đề xuất thay bằng quan sát hữu hạn trong 128 batch hiệu chuẩn của sweep 9112856. Độ lệch lớn nhất giữa cap primary và cap ở slope 1 là 4.639622019908529e−13 theo metrics.log. Điều này chỉ so sánh cap. Thuật toán sweep đưa nghiệm linear riêng vào danh sách và chỉ thêm slope lớn hơn nó. Không suy ra cùng nghiệm clipping cho mẫu khác, cũng không bảo đảm mọi mẫu có nghiệm. Muốn bảo đảm bao hàm, phải đưa trực tiếp cả hai tham số đã fit thành công vào danh sách và quy định xử lý thất bại trước thử nghiệm mới.

## C035

Giữ nguyên REFUTED cho mọi dịch chuyển đo được không hạn chế. Đề xuất yêu cầu D đo được và E|D(x)| hữu hạn dưới luật periodic ở population.tex. Với mỗi nhánh đặt R=Y−8−D(x). R khả tích, độc lập với E=b−8 là Gaussian tâm 0 không suy biến. Điều kiện theo R=r, biến r−E có xác suất dương ở cả hai phía của 0. Hai phần dương và âm đều có kỳ vọng dương nên E|r−E|>|r|. Tích phân bất đẳng thức nghiêm được bảo toàn do hai vế hữu hạn. Với harm, cùng trừ MAE của baseline b. Đây là so sánh giữ D cố định, không phải so sánh sau fit lại.

Phản ví dụ cũ D(0)=0, D(x)=1/|x| khi x≠0. Mật độ x=A+ξ dương liên tục quanh 0 nên có cận dưới dương trên một lân cận. Mỗi vành nhị phân đủ nhỏ đóng góp ít nhất cùng một hằng số dương vào E|D|. Trừ biến khả tích không khắc phục phân kỳ. Cả hai MAE vô hạn. Kiểm tra hữu hạn trong regression.py minh họa cận dưới này, không thay cho lập luận giới hạn.

Không thay manuscript, protocol hay spec gốc. Không dùng đề xuất này để đóng C033 hoặc C035.
