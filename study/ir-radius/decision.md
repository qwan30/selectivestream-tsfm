# Dừng nhánh thuật toán tại dev

Ngày 04/12/2026. Đối chứng đã chứng nhận **15/15 cặp** trên 12 chủ đề TREC DL’19. Tiêu chí đã khóa là dừng khi đối chứng chứng nhận được ít nhất 13 cặp. Cả 31 chủ đề xác nhận tiếp tục được giữ kín ở mức nhãn và thứ hạng, chỉ ID công khai được dùng để khóa phân vùng. [Giao thức và dấu thời gian](registration.json) · [Quyết định máy đọc được](decision.json)

### Cặp nào thực sự có thể đảo hạng?

Mỗi lần thay dùng một điểm chấm khác mà con người đã cho đúng tài liệu trong đúng chủ đề. Hiệu điểm dưới đây là nDCG@10 trung bình của bên thắng ban đầu trừ bên còn lại. Số âm sau thay nghĩa là bên thắng đã đổi. Mỗi hàng có danh sách chỉnh sửa phát lại được và cận chứng minh ít hơn số lần đó thì chưa thể đảo.

| Bên thắng ban đầu | Hệ đối chiếu | Hiệu điểm ban đầu | Số thay đổi tối thiểu | Hiệu điểm sau thay |
|---|---|---:|---:|---:|
| p_bert | TUW19-p1-f | +0,006910 | 1 | −0,002261 |
| idst_bert_p1 | p_bert | +0,022122 | 3 | −0,000548 |
| idst_bert_p1 | TUW19-p1-f | +0,029031 | 4 | −0,001956 |

Ở hàng đầu, đổi điểm tài liệu `5703400` của chủ đề `104861` từ 2 thành 0 là đủ. Tài liệu đứng hạng 1 ở p_bert và hạng 3 ở TUW19-p1-f. Hai người chấm phụ đều đã cho điểm 0. Với **12 cặp còn lại**, mọi tổ hợp tối đa năm thay đổi được phép đều giữ nguyên bên thắng. Hai cặp đảo hạng có chênh lệch ban đầu ít nhất 0,01 cùng liên quan đến idst_bert_p1. Các số liệu mô tả độ nhạy của 12 chủ đề và sáu hệ đã chọn, chưa đo xác suất đảo hạng khi một người khác chấm lại. [Toàn bộ 15 cặp](pairs.tsv) · [Từng chỉnh sửa và chứng nhận](certificates.json)

### Kiểm đúng và sai lệch khi thực thi

- Hai bộ giải khớp oracle trên 120 ca sinh với seed 20261203 (22.431 tổ hợp) và 10 ca đối kháng riêng (86 tổ hợp). Trong một phản ví dụ, thay điểm tài liệu ngoài top 10 của cả hai hệ vẫn đổi bên thắng do làm thay đổi mẫu số của một chủ đề. Một ca khác phát hiện lỗi đếm cả hai điểm thay thế của cùng một tài liệu. [Ca đối kháng](controls.json) · [Kết quả vét cạn](oracle-results.json) · [Cổng trước khi chấm dev](synthetic-gate.json)
- Bộ chấm đối chiếu với `trec_eval` đã khóa phiên bản trên 72 điểm theo chủ đề và sáu điểm trung bình. Sai lệch tuyệt đối lớn nhất là 0,00004982 ở đầu ra làm tròn bốn chữ số. Lượt dev dùng 0,61 giây CPU cho tiến trình Python, 0,82 giây thực và đỉnh 26,34 MiB RAM cho tiến trình đó. [Kiểm scorer](scorer-check.json) · [Phân bố dữ liệu theo chủ đề](topic-coverage.tsv)
- Chủ đề 168216 xuất hiện trong hai tệp chấm đầy đủ và sáu tệp bổ sung chỉ có 2–4 dòng. Kiểm tra đầu vào ban đầu yêu cầu đúng hai tệp. Sau khi ghi nhận ngoại lệ, lượt chính dùng mọi điểm khác thực sự có trong tám tệp. Chạy đối chiếu chỉ với hai tệp đầy đủ cho cùng 15 kết luận và cùng ba danh sách chỉnh sửa. Khoảng điểm của phân tích phụ đổi một phần. [Biên nhận ngoại lệ và so sánh](inputs-deviation.json)
- Ứng viên dừng ở cổng đối chứng trong phép so sánh đã đăng ký. Hồ sơ cũng ghi một lượt kiểm ứng viên **ngoài giao thức** trên dev sau đó. Kết quả chẩn đoán này không tham gia quyết định. Bộ kiểm cuối tính lại cận chứng minh và phát lại ba danh sách chỉnh sửa mà không gọi ứng viên. Cả 15 cặp và 15 mã băm của hồ sơ khóa đều khớp. [Biên nhận kiểm độc lập](verification.json)

### Tái lập trên CPU

Trong thư mục này, chạy `python -B verify_decision.py` để kiểm tệp đầu vào dev, cận và ba phản ví dụ từ các tệp bàn giao. Chạy `python -B oracle.py run --out replay-oracle.json` với đường dẫn đầu ra mới để vét lại 120 ca và 10 đối chứng. Tổng số tổ hợp, kết luận và các danh sách chỉnh sửa trong hai lượt oracle đã được đối chiếu. [Báo cáo kỹ thuật](REPORT.md) · [Nguồn dữ liệu và mã băm](manifest.tsv)

Đối chiếu tài liệu sau khi đóng dev cũng ghi nhận hai hướng gần. Oyarhoseini và cộng sự xét tác động của việc sửa các lượt so sánh lên bảng Bradley–Terry. Khosravi và Huo tính ngân sách nhiễu cho tuyên bố thống kê theo thời gian. Cả hai củng cố tiền lệ về đánh giá độ bền của bảng xếp hạng. Quyết định dừng pilot này đến từ kết quả đối chứng trên dev. [Oyarhoseini và cộng sự](https://arxiv.org/abs/2605.15761) · [Khosravi và Huo](https://arxiv.org/abs/2610.10597)
