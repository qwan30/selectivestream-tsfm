# Đề xuất biên tập cho v9

Không thay đổi bản gốc. Xếp theo ảnh hưởng đến phạm vi phát biểu.

1. **Major · C033.** Bỏ bảo đảm bao hàm phổ quát. Với 8.192 quan sát cân bằng dấu, 6.144 cặp (|x|,u)=(0.25, −1) và 2.048 cặp (1, 0.8), u là phần dư novel có dấu theo x. Hai ngưỡng 0,07 và 0,99 cùng đạt 0,035 nhưng cách chọn khoảng tìm nghiệm khác nhau trả hai kết quả. Hệ số tuyến tính là 174/175. Chỉ báo cáo quan sát của 128 batch đã thử. Đưa cả hai nghiệm đã fit vào danh sách là thay đổi thuật toán cho nghiên cứu mới.
2. **Major · C035.** Thêm điều kiện E|D| hữu hạn. Lấy D(0)=0 và D(x)=1/|x| ở nơi khác. Mật độ của quan sát có nhiễu Gaussian dương liên tục gần 0 làm E|D| phân kỳ. Khi các dịch chuyển khác khả tích, cả hai MAE vô hạn. Phản ví dụ không áp dụng cho lớp bị chặn trong bảng. Xem [điều kiện](../../counterexamples/README.md), [đặc tả sửa riêng](../v9r27/CORRECTED_SPEC.md) và [kiểm tra hồi quy](../v9r27/regression_R5.py).
3. **Major · C006.** Chọn mật độ cục bộ và bổ sung hạng khối lượng tại 0 theo [đề xuất](../R13/CORRECTED_SPEC.md). Kết luận đảo thứ tự đúng cho cả hai miền. Lỗi nằm ở công thức trong chứng minh. Nếu ghi rõ mật độ toàn cục thì p=0. Không thay đặc tả cũ.
4. **Major · C017, C022, C024, C034, C038, C065.** Hạn chế tuyên bố xác minh lịch sử. Hai prompt cũ có 11/12 script, thiếu analysis/figure.py dù ZIP có tệp. Dữ liệu thực địa thiếu khóa nối và nhãn độc lập. Không coi số 0 gán sẵn là kết quả đo. Không chuyển hệ số phạt giữa mô hình periodic và plateau. Cận Student 0,03612 và 0,03596 là cận xấp xỉ cho trung bình, vẫn có 22 và 21 trên 256 lần fit vượt 0,05.
5. **Minor · C018, C019, C036, C037.** Sửa hai cận p làm tròn xuống thành ≤5,48×10⁻²² và ≤3,03×10⁻¹¹. Giữ nguyên 12 quyết định Holm. Biên giảm với Laplace ở 5/6 cặp. Xem [đối soát](../v9r27/EMPIRICAL.md) và [phụ lục](../v9r27/ADDENDUM.md).

Các thay đổi về mô hình, thu thập nhãn mới, chạy lại holdout hoặc thay quy tắc chọn nghiệm đòi hỏi nghiên cứu riêng. Sai số trình bày có thể sửa trên nguồn hiện tại mà không thay protocol.
