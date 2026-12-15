# Phản biện v2 · Dự báo ở lần quay lại đầu tiên

**Đối tượng** là bản preprint v6 ngày 14/12/2026 và bản ẩn danh tương ứng, gồm cả Phụ lục A–D. Đây là phản biện nội bộ phục vụ tác giả. Bản sửa giữ tiếng Anh của bài báo. Bản gốc, dữ liệu đã chấm và tiêu chí quyết định được giữ nguyên.

## 1. Giảm thiên lệch khi cùng mô hình viết và chấm

Tôi tìm theo các thuật ngữ dưới đây trước khi chọn tiêu chí sửa. [Mô tả GPT‑6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) đề cập hiệu năng ở mức medium. Không có căn cứ từ đó để coi high là người phản biện độc lập. Đây là các rủi ro có thể kiểm tra, chưa phải chẩn đoán nhân quả về cuộc trò chuyện trước. Không có thí nghiệm A/B trực tiếp cho Astra trong lượt này.

| Từ khóa và bằng chứng | Quy tắc dùng cho bài này |
|---|---|
| [Self-preference, self-recognition](https://proceedings.neurips.cc/paper_files/paper/2024/hash/7f1f0218e45f5414c79c0679633e47bc-Abstract-Conference.html) và [authorship attribution](https://aclanthology.org/2026.findings-emnlp.1571/) | Tách người sửa và phiên đọc mới. Đưa bản ẩn danh, giấu điểm và khuyến nghị cũ. Chỉ nhận phát hiện có vị trí và chứng cứ. |
| [Correlated errors, algorithmic monoculture](https://arxiv.org/abs/2506.07962) | Hai phiên cùng họ có thể cùng sai. Không bỏ phiếu. Chấm lại từ ma trận, tính lại tích phân bằng cách khác và tìm phản ví dụ. |
| [Sycophancy](https://proceedings.iclr.cc/paper_files/paper/2024/hash/0105f7972202c1d4fb817da9f21a9663-Abstract-Conference.html), anchoring, confirmation bias | Tách ý kiến tác giả và kết luận của báo cáo đính kèm khỏi dữ liệu. Kiểm tra cả trường hợp clipping thắng và thua. Tìm đối chứng đã có trong phụ lục trước khi kết luận thiếu. |
| [Position bias, verbosity bias, self-enhancement](https://arxiv.org/abs/2306.05685) | Đọc một bản mỗi lần, dùng chênh lệch có dấu và đối chiếu hai chiều. Khi phải chọn giữa hai văn bản, đổi thứ tự A/B và B/A. Nếu đảo kết luận, giữ trạng thái chưa rõ. |
| [Intrinsic self-correction](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8b4add8b0aa8749d80a34ca5d941c355-Abstract-Conference.html) và [overthinking](https://aclanthology.org/2026.findings-acl.1199/) | Medium có thể lập bảng claim–evidence. High nên giải lại phần khó từ dữ kiện gốc. Mọi thay đổi phải có kiểm tra bên ngoài câu trả lời. Không sửa chỉ vì vòng sau tự tin hơn. |
| Adaptive overfitting, outcome switching, optional stopping | Khóa tiêu chí và dữ liệu cũ. Chỉ lặp biên tập, phép tính quần thể và kiểm tra hồi quy. Không lặp kiểm định xác nhận đến khi có kết quả đẹp. |

Để so medium với high trong tương lai, cố định phiên bản mô hình, quyền truy cập, ngân sách công cụ và bộ bản thảo ẩn danh có lỗi cài sẵn lẫn mệnh đề đúng. Chấm độc lập với đáp án do chuyên gia khóa trước. Đổi thứ tự ngẫu nhiên, giữ nhiều lần chạy trên mỗi bản. Báo cáo riêng tỷ lệ phát hiện lỗi nghiêm trọng, báo sai, sửa đúng thành sai, lỗi cùng bỏ sót, chi phí và chênh lệch ghép cặp theo bản thảo. Không đưa bản dùng để tinh chỉnh prompt vào tập đánh giá. Hai mức effort là hai điều kiện đo.

## 2. Phiếu phản biện trước khi sửa

**Quyết định với v6 — sửa lớn trước khi nộp.** Hai tiêu chí [TMLR](https://jmlr.org/tmlr/acceptance-criteria.html) là độ thuyết phục của bằng chứng và điều độc giả có thể học. Phép so sánh đã khóa có bằng chứng tốt. Đóng góp đáng đọc hơn nằm ở câu hỏi liệu thay đổi hàm hiệu chỉnh có làm đảo thứ hạng ngay khi hai quy tắc đều đọc cùng một tín hiệu.

| Mã | Phát hiện kiểm tra được | Điều kiện đóng |
|---|---|---|
| A1 · P0 | §3–4 so clipping với hai mức khớp proxy. Cùng lúc thay đổi độ phân giải, dạng hàm và tiêu chí fit. Không nhận diện tác dụng riêng của số bit. | Tách đối chứng liên tục và thay đổi số lớp với cùng mục tiêu. Giới hạn kết luận. |
| A2 · P0 | Thiếu linear khớp rủi ro ở nguồn liên tục. Phụ lục B có tag mean, nhưng hệ số 0.420 bị loại vì 0.0548 > 0.045 và hệ số 0.225 thuộc nguồn [2,6]. | Dùng cùng x, b, luật nhiễu, chi phí và miền hành động. Ghi rõ đâu là phép tính hậu nghiệm. |
| A3 · P1 | §2 đúng trong miền đã nêu. Công thức posterior biết dấu khác với x có thể sai dấu. Tâm 8 đã biết nhưng dự báo dùng b ngẫu nhiên. | Viết điều kiện đúng cho x, kiểm tra trường hợp tâm đã biết và giải thích cơ chế đảo chiều. |
| A4 · P1 | Abstract nêu hỗn hợp 75% còn bất định, bỏ sót trường hợp cả ba cận dưới tại W=4 đều vượt 0.05. | Công bố cả hai. Tách 0.035 lúc fit, 0.05 lúc đánh giá, ±0.005 cho TOST và chi phí phân nhóm. |
| A5 · P1 | Bốn chu kỳ làm mất tác động pha lên trung bình. Đỉnh quay lại được biết, hai biên độ cách nhau gần 44 độ lệch chuẩn. Một lần fit mỗi nguồn. | Thử sai thời điểm đỉnh và độ nhạy hiệu chuẩn. Giữ khoảng tin cậy lịch sử có điều kiện trên lần fit. |
| A6 · P1 | Phụ lục D có 91 cửa sổ dự kiến nhưng 0 sự kiện đủ điều kiện. Không quan sát hai tương lai cho cùng một sự kiện thực. | Chỉ kết luận về mô phỏng. Không đổi tiêu chí chọn sự kiện hay tự thu thập dữ liệu. |
| A7 · P1 | Kiểm toán v6 chỉ gắn với phiên bản cũ. Một đợt review cùng họ từng cho qua trước khi phát hiện A2. | Kiểm tra lại số, nguồn, PDF và gói mới. Ghi phạm vi kiểm tra độc lập thực tế. |

**Bằng chứng giữ nguyên.** Chấm lại 7 block từ forecast và target đã lưu, kiểm hash, ghép thành viên trong cặp và chia hai tầng. Block 85 có 65.536 cặp. Clipping trừ hai mức cho MAE khi tải cũ quay lại (ABA) là −0.02854, CI 95% [−0.02914, −0.02794]. Chênh lệch MAE khi tải mới xuất hiện (ABC) có CI 90% [−0.00115, +0.00006], nằm trong biên tương đương đã định. Cận trên 95% cho hại trung bình là 0.03816 và 0.03880. Cả bốn điều kiện đạt. Ngưỡng −0.01 chỉ để tham khảo. Kiểm định cũ so với sign lần đầu không đạt tương đương, lần lặp đạt. Không gộp hai lần.

## 3. Hợp đồng vòng phản biện và sửa

1. Khóa bản, hash, giả thuyết, chiều chênh lệch, tài liệu nguồn và giới hạn. Câu hỏi phản chứng là clipping có còn MAE thấp hơn linear khi cùng h = 0.035 dưới nhiễu hay không. Chấp nhận cả hai hướng và hòa. Giữ nguyên mọi đối chứng bất lợi.
2. Phiên đọc mới lập danh sách lỗi theo trang, mệnh đề, phép bác bỏ, bằng chứng, mức độ và cách xác minh. P0 làm sai kết luận chính, P1 ảnh hưởng diễn giải hoặc tái lập, P2 là trình bày. Bỏ phiếu và điểm tổng hợp không đóng lỗi.
3. Sửa nhỏ theo nguyên nhân. Kiểm lại phép tính ở hai độ phân giải, kiểm độc lập bằng biểu diễn khác, so nguồn với bảng, biên dịch và xem trang. Hoàn tác phần gây hồi quy. Ghi cả bất đồng vào nhật ký.
4. Đưa bản đã sửa cho phiên mới trước khi tiết lộ lịch sử. Nếu còn lỗi có chứng cứ thì sửa và kiểm lại. Một thay đổi nội dung đặt lại số lượt sạch. Dừng bản thảo khi hai lượt mới trên cùng nội dung không có P0/P1 còn xử lý được, hoặc sau bốn vòng ghi rõ phần chưa đạt. Lỗi ngoài phạm vi không tự biến thành đạt. Tách quyết định nộp khỏi quyết định dừng biên tập.
5. Không gửi bài, chuyển bản thảo cho dịch vụ ngoài, tạo dữ liệu xác nhận hay điều chỉnh ngưỡng theo kết quả. Mọi thay đổi ở phân tích mới đều là thăm dò.
