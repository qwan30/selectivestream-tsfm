# Kết quả bổ sung sau đối chiếu

## C022 · thiếu một script trong hai prompt review

[provenance.log](provenance.log) cho 295 mục trong ZIP TMLR, 293 hash artifact trùng receipt. Hai mục còn lại là analysis-audit.json và analysis-receipt.json. Digest manifest trùng và receipt trong ZIP khớp byte với tệp v9. 234 tệp archive trùng nguồn chỉ định bởi review/package.py. 39 mục của snapshot baseline cũ trùng hash. Hai bản ghi input review ghi đúng hash PDF và ZIP v9. Đây là sự nhất quán nội bộ, không chứng thực lịch sử hoặc việc reviewer đã đọc mã.

[extracts.log](extracts.log) xác nhận toàn bộ 23 đoạn trích được liệt kê cho mỗi prompt sau chuẩn hóa xuống dòng. So với 12 script trong trial, study và analysis, chỉ 11 có trong prompt. [A/parity.log](A/parity.log) kiểm tra trực tiếp toàn văn, kể cả những tệp ngoài danh sách. Cả hai thiếu analysis/figure.py, script tạo noise.pdf. Script này có trong ZIP. Đề xuất sửa “complete code extracts” thành “the supplement contained all 12 scripts, of which 11 were embedded in the review prompts”. Không suy ra người đánh giá không thể mở ZIP. C022 giữ PARTIALLY_REPRODUCED vì mệnh đề về trích dẫn mã đầy đủ thất bại dù dữ liệu dựng lại có hỗ trợ.

## C044, C045, C048, C059 · tích phân thích nghi

[quadrature.log](quadrature.log) dùng công thức folded normal trực tiếp và tích phân thích nghi trên phân bố biên độ có dấu để kiểm tra 60 cặp bước của grid. Sai số MAE tối đa 8.89×10⁻¹⁶, độ lệch phương trình dừng tối đa 1.92×10⁻¹², độ lệch harm so với .035 tối đa 2.66×10⁻¹⁵. Cực tiểu trên grid là .2703241031 tại .675, kế tiếp .2704314246 tại .700. Không suy ra cực tiểu trên mọi cut thực. q=.1506928443. Cận trên của sai số đạo hàm do bỏ đuôi Gaussian xấp xỉ 9.01×10⁻¹²⁸.

Với s=.08747344257535218 đọc từ optimal_rule.json, giải lại phương trình ngân sách ngoài và phương trình hành động bên trong cho aₛ=.879074357689281 và MAE=.1889117262618982. s được tính độc lập trong metrics.log bằng phép tìm nghiệm khác. Đây là kiểm tra số cho luật đều. Trong DAG_AUDIT.md phần C007, ký hiệu a trong hai công thức cuối chỉ slope khớp moment, khác với hệ số của phương trình tối ưu ở đầu mục.
