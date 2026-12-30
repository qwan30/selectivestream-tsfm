# Phản biện chéo và kiểm chứng bản v8

[Bài ẩn danh](release/first-return-v8/paper/manuscript.pdf) · [Gói tái lập](release/selectivestream-first-return-v8-tmlr.zip) · [Nguồn LaTeX](release/selectivestream-first-return-v8-overleaf.zip) · [Báo cáo v2 của vòng trước](report-v2.md)

**Kết luận trước khi nộp** — [Phiên phản biện cuối](release/first-return-v8/review/11-focused/review.md) đánh giá v8 **Ready, 7/10**. Claude và Gemini đều từng đánh giá v7 chưa sẵn sàng. Bản 12 trang hiện tại đã được kiểm tra lại với dữ liệu mới và phép so sánh trực tiếp. Bằng chứng chỉ đủ cho kết luận về mô hình vô hướng. Chưa gửi OpenReview.

## Kết luận khoa học

Khi dự báo lần quay lại đầu tiên, clipping giữ nguyên những biên độ nhỏ và chặn các hiệu chỉnh lớn. Co tuyến tính dành nhiều ngân sách hơn cho biên độ lớn. **Ở cùng mức chi phí trung bình trên tải mới, thứ hạng phụ thuộc vào nhiễu của tải quay lại.** Trong mô hình có lịch sử chính xác, chi phí bậc hai và nhiễu Gaussian chỉ ở nhánh quay lại, Mục 2 chứng minh có đúng một điểm đảo thứ hạng nếu trần có tác dụng và phân phối có ít nhất hai biên độ dương phân biệt. Tính duy nhất còn đúng với tải mới độc lập, đối xứng, có kỳ vọng trị tuyệt đối hữu hạn và mật độ dương không tăng trên (0, 6), bao gồm Gaussian. Riêng với chi phí bậc hai của tải mới đều, nghiệm tối ưu ở nhiễu hữu hạn dương tốt hơn cả hai quy tắc.

Điểm cắt 0,08747 chỉ thuộc ví dụ có biên độ phân bố đều từ 0 đến 1,5 và ngân sách 0,035. Thí nghiệm ở Mục 3 thay đổi cả cách quan sát lịch sử, luật tải mới và cách hiệu chỉnh. Hai mức nhiễu của thí nghiệm kiểm tra chiều của chênh lệch. Chúng không xác định được số điểm cắt.

**Khi chỉ có nhãn tải mới, việc chọn quy tắc có một giới hạn cơ bản.** Hai mô hình có thể sinh cùng dữ liệu huấn luyện nhưng nằm ở hai phía điểm đảo thứ hạng. Mọi cách chọn dựa trên dữ liệu đó đều có cùng xác suất chọn clipping ở cả hai mô hình, nên không thể luôn chọn đúng. Mục 5 tính cận dưới cho sai số tăng thêm và nêu các giả định cần để dùng hai nhóm sự kiện có nhãn khác nhau.

## Các vòng đọc độc lập

| Bản đưa cho reviewer | Đánh giá | Quyết định |
|---|---|---|
| v7 ẩn danh, [Claude Opus 5.5 High](release/first-return-v8/review/01-opus/review.md) | 4/10, chưa sẵn sàng | Tách rõ trường hợp biết tâm, ước lượng tâm và buộc dùng trung bình bảo trì. Tính lại so sánh cùng ngân sách. |
| Cùng bản v7, [Gemini 4 Neon High](release/first-return-v8/review/01-gemini/review.md) | 4,5/10, chưa sẵn sàng | Đưa định lý lên trước, thử co có trần, tải mới Gaussian và chi phí quan sát từ mẫu. Giữ các thử nghiệm âm và rút gọn lịch sử. |
| v8, 13 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/02-gemini/review.md) | 7/10, gần sẵn sàng | Nêu nguồn gốc hệ số 0,82, điều kiện chi phí bậc hai, tối ưu lại tất cả 60 ngưỡng và bổ sung nghiệm tối ưu khi có nhiễu. |
| v8, 14 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/03-gemini/review.md) | 5/10, chưa sẵn sàng | Reviewer đồng ý với chứng minh nhưng cho rằng thí nghiệm cũ chưa kiểm tra câu hỏi ở tiêu đề. Thiết kế một phép thử trực tiếp có dữ liệu mới và hiệu chỉnh thực nghiệm. |
| v8, 15 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/04-gemini/review.md) | 7,5/10, gần sẵn sàng | Nêu giới hạn lưới hệ số, làm rõ công thức khi sai thời điểm đỉnh, sửa tóm tắt và giải thích vì sao thí nghiệm trước giữ cùng một mốc dự báo. |
| v8, 15 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/05-final/review.md) | 6/10, gần sẵn sàng | Chuyển thí nghiệm cũ sang Phụ lục A, đưa đối chứng tuyến tính lên đầu Mục 4, tách phân tích lưới hạn chế ra Phụ lục E ở bản đó (nay là D), làm rõ giả định mô phỏng từ phần mở đầu. |
| v8, 16 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/06-release/review.md) | 7/10, gần sẵn sàng | Đưa định nghĩa mô hình, hai quy tắc, lưới ngưỡng và tiêu chí khớp chi phí lên trước kết quả ở Mục 4 để người đọc không phải mở phụ lục. |
| v8, 16 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/07-check/review.md) | 6/10, gần sẵn sàng | Nêu tên đối chứng cho cả hai chênh lệch MAE, bỏ thí nghiệm phụ khỏi tóm tắt, nêu rõ mô hình vô hướng trong tiêu đề và giới hạn của kiểm định hai mức nhiễu. |
| v8, 16 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/08-audit/review.md) | 7/10, gần sẵn sàng | Nêu rõ không có sự kiện thực địa đủ điều kiện ở Mục 1, rút gọn lịch sử thí nghiệm, giải thích chi phí cục bộ của nhiễu và cách tìm hệ số. |
| v8, 16 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/09-final/review.md) | 5/10, chưa sẵn sàng | Mở rộng chứng minh sang các luật tải mới có mật độ đối xứng giảm dần theo độ lớn, gồm cả Gaussian. Thử lại với đối chứng thích nghi trên mẫu mới, lưới rộng hơn và đủ cả hai quy tắc gốc. |
| v8, 17 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/10-review/review.md) | 5/10, chưa sẵn sàng | Bỏ năm trang về phép thử lượng tử hóa cũ khỏi PDF, giữ hồ sơ tái lập trong ZIP. Chuyển cận xấp xỉ sang Phụ lục C. Làm rõ khả năng nhận diện từ dữ liệu có nhãn và chứng minh giới hạn khi thiếu nhãn quay lại. |
| v8, 12 trang, [Gemini 4 Hydrogen High](release/first-return-v8/review/11-focused/review.md) | 7/10, sẵn sàng | Không còn điểm chặn kỹ thuật. Giữ nguyên PDF và ZIP đã được đọc. |

Điểm số là ý kiến của từng phiên. Không lấy trung bình hoặc diễn giải thành xác suất TMLR nhận bài. Kết quả 7 rồi 5 từ hai phiên cùng dòng mô hình với hai bản khác nhau cho thấy rủi ro khi dùng điểm làm điều kiện dừng duy nhất. Các bản v8 được đọc bằng những phiên mới của cùng dòng Gemini. Không thể suy ra nhiều nhà cung cấp cùng tán thành bản cuối.

### Cách quyết định có cần sửa tiếp

1. Đọc độc lập bản ẩn danh trong phiên mới. Tách lỗi có thể kiểm tra khỏi sở thích biên tập và ghi nhận cả đánh giá bất lợi.
2. Đối chiếu từng nghi vấn với công thức, mã hoặc kết quả. Nếu cần thử giả thuyết nảy sinh sau khi đọc kết quả, dùng mẫu mới và ghi rõ phần thăm dò.
3. Khi sửa nội dung, dựng lại PDF và ZIP, chạy lại phép tính rồi chuyển cho phiên mới. Mã băm trong [biên nhận phản biện cuối](release/first-return-v8/review/final-review.json) xác định đúng bộ tệp đã đọc.
4. Dừng ở vòng 11 vì không còn lỗi kỹ thuật được chỉ ra, các phép tính tái lập được và bản thân bài đã giới hạn phạm vi kết luận. Những đề xuất tùy chọn còn lại gồm nhắc lại cách chọn hệ số 0,82 trong chú thích Bảng 3 và 4, giải thích thang đo sớm hơn và bổ sung hình nghiệm tối ưu. Mục 4.1 đã công khai cách chọn hệ số.

### Cách tách người viết khỏi người chấm

Đã sửa cấu hình dự án trong [.aris/reviewer.json](.aris/reviewer.json) và bật cầu nối Antigravity trong cấu hình Codex trên máy. Lựa chọn đầu tiên không còn xuất hiện trong danh sách mô hình của CLI. Sau khi Neon và Opus ngừng xuất hiện trong phiên chạy sau, cấu hình mặc định được chuyển sang [Hydrogen High](release/first-return-v8/review/route-final.json). Mỗi lần đều kiểm tra nhãn mô hình trả về và mã phiên riêng. Các tệp response.json cung cấp bằng chứng do công cụ trả về. Không có xác thực độc lập hạ tầng phía nhà cung cấp.

Hai phiên v7 nhận [cùng PDF ẩn danh](release/first-return-v7/review-stage/blind/manuscript.pdf), mã SHA-256 bắt đầu bằng fe88c0129389. Các phiên phản biện bài chỉ có hai tệp trong thư mục đọc, gồm PDF ẩn danh và ZIP. Prompt kèm nội dung trích xuất để hỗ trợ công cụ đọc. Không kèm tên tác giả, điểm mục tiêu, nhận xét cũ hay lời biện hộ. Người đọc bên ngoài không chạy mã. Các lần tái lập và kiểm tra số học được thực hiện riêng trên máy. Nhật ký phản biện nằm ngoài gói nộp vì có đường dẫn cục bộ và thông tin phiên.

## Thử nghiệm trực tiếp sau phản biện

Thiết kế mới được đề xuất sau khi đã xem các kết quả cũ. [Giao thức](release/first-return-v8/trial/protocol.md), [mã và dữ liệu khóa](release/first-return-v8/trial/freeze.json), [phản biện phương pháp độc lập](release/first-return-v8/review/method.json) và [kết quả kiểm tra mã băm](release/first-return-v8/review/freeze.log) được lưu trước khi sinh dữ liệu đánh giá mới. Đây là khóa cục bộ, không có dấu thời gian công khai. Không dùng lại các khối đánh giá cũ để chọn hệ số.

Mỗi lần trong 256 lần lặp có 8.192 tình huống hiệu chỉnh và 4.096 tình huống kiểm tra mới. Cùng một tình huống được chấm ở cả hai mức nhiễu. Đơn vị suy luận là lần lặp có hiệu chỉnh lại, nên số quan sát độc lập của phân tích là 256. Tâm thay đổi theo tình huống và không được cung cấp cho quy tắc dự báo. Hai quy tắc chính ước lượng chi phí từ tải mới quan sát được. Biến thể chọn hệ số còn cần nhãn của tải quay lại.

| Nhiễu quay lại | MAE clipping | MAE co tuyến tính | Chênh lệch tuyến tính trừ clipping, khoảng 90% |
|---|---:|---:|---|
| 0,01 | 0,25224 | 0,27111 | +0,01887 [0,01770 đến 0,02004] |
| 0,35 | 0,40124 | 0,38080 | −0,02044 [−0,02125 đến −0,01963] |

Chênh lệch chi phí trung bình trên tải mới là −0,00016, khoảng 90% từ −0,00045 đến +0,00014 nằm trong biên ±0,005. Cận trên một phía 95% là 0,03612 và 0,03596, đều dưới 0,05. [Kết quả](release/first-return-v8/trial/results.json) và [kiểm tra độc lập từ mảng số](release/first-return-v8/trial/audit.json) khớp cả sáu điều kiện của quyết định chung. Khoảng Student là xấp xỉ. Quy tắc chọn hệ số chỉ được mô tả, không thuộc kết luận xác nhận.

Ở nhiễu cao, quy tắc chọn hệ số chạm mức thấp nhất 0,75 trong 249/256 lần. Hệ số tuyến tính trung vị là 0,640 và nằm dưới lưới trong 250/256 lần. Đây là thống kê mô tả tính sau phản biện. Không thay lưới và không thử lại các hệ số mới trên mẫu đã xem.

### Kiểm tra thăm dò sau vòng 9

Mục 3 dùng thêm [128 lần mô phỏng mới](release/first-return-v8/analysis/adaptation.py) với hạt giống 9112856. Mỗi lần có 8.192 mẫu hiệu chỉnh và 4.096 mẫu kiểm tra. Mười mức nhiễu dùng chung các tình huống trong mỗi lần mô phỏng. Quy tắc thích nghi được xem nhãn quay lại ở bước hiệu chỉnh và luôn có thể chọn clipping hoặc co tuyến tính. Thử nghiệm này không thay đổi dữ liệu hay tiêu chí của phép thử đã khóa.

[Chênh lệch MAE giữa co tuyến tính và clipping](release/first-return-v8/analysis/adaptation.json) đổi dấu giữa 0,10 và 0,13 trên lưới mô phỏng. Ở độ lệch chuẩn 0,35, MAE trung bình là 0,3974 với clipping, 0,3783 với co tuyến tính và 0,3772 với quy tắc thích nghi. Quy tắc thích nghi đạt MAE trung bình thấp nhất ở cả 10 mức, nhưng chi phí trung bình trên tải mới là 0,03639–0,03661 so với khoảng 0,03626 của hai quy tắc kia. Kết quả này chưa đủ để kết luận quy tắc thích nghi tốt hơn ở cùng chi phí. Không có nhãn quay lại thì cũng không thể chọn hệ số bằng cách này.

## Những điểm không nên suy rộng

* Giả định biết tâm từng làm cho quy tắc dùng trung bình bảo trì kém đi một cách có hệ thống. Mục 4 tính riêng ba trường hợp. Trong thí nghiệm mới, hai quy tắc đều dùng cùng một tâm ước lượng.
* Hệ số 0,82 của phần thăm dò được chọn sau khi nhìn quy tắc hậu nghiệm. Nó không dùng hết ngân sách 0,050 và không được coi là lựa chọn tối ưu chung.
* Với hai mức, ngưỡng tốt nhất trong 60 ngưỡng cho MAE 0,27032. Kết luận chỉ bao phủ lưới đó. Trường counterexample trong population.json dùng bốn bước 0,125, 0,375, 0,635 và 0,91 với ngưỡng 0,30, 0,62 và 0,98. Bảng 5 dùng các khoảng cách đều, nên các giá trị không cần trùng nhau.
* Không dùng đề xuất chặn độ lớn ở căn bậc hai của 0,6 làm bảo đảm theo từng lịch sử. Với tâm ước lượng còn có hạng chéo phụ thuộc sai số của tâm. Trong thí nghiệm cũ, thu hẹp phân phối tải mới khiến cả ba chính sách đã hiệu chỉnh vượt mức 0,05.
* Không tìm được sự kiện thực địa vừa có tín hiệu đúng thời điểm vừa có nhãn độc lập. Bài không chứng minh an toàn cho từng tình huống hoặc khả năng triển khai ngoài mô phỏng. Không huấn luyện lại các mô hình GPU lịch sử.

## Tài liệu kiểm tra

* [Sổ quyết định qua từng vòng](release/first-return-v8/review/decision.tsv) và [ảnh thu nhỏ 12 trang](release/first-return-v8/review/pages-final.png).
* [Biên nhận kiểm tra phân tích](release/first-return-v8/analysis-receipt.json) gồm tám nhóm kiểm tra và 269 mã băm tệp. ZIP có 271 tệp tính cả hai hồ sơ kiểm tra. Các nhóm kiểm tra gốc áp dụng cho thí nghiệm lịch sử. Thí nghiệm mới có thêm phép kiểm tra riêng từ mảng đo.
* [Nhật ký tái lập từ ZIP](release/first-return-v8/review/replay-11.log) gồm hai lần biên dịch, kiểm tra số, bảy khối lịch sử và phép thử lấy mẫu mới. [Bản ghi đầu vào lần đọc cuối](release/first-return-v8/review/11-focused/input.json) ghi mã băm PDF, ZIP và biên nhận.
* [Đối chiếu phiên và mã băm](release/first-return-v8/review/binding.log) và [kiểm tra gói phát hành](release/first-return-v8/review/release-11.log). Kiểm tra ẩn danh bao phủ PDF, ZIP và thư mục nguồn paper. Hồ sơ phản biện riêng có đường dẫn cục bộ, không thuộc phạm vi công khai.

## Kiểm tra trước khi nộp

Hai tệp dành cho OpenReview là PDF ẩn danh và ZIP tái lập ở đầu báo cáo. ZIP Overleaf chỉ dùng để biên tập. Không gửi bản v7 có tên tác giả, nhật ký review, báo cáo tiếng Việt hoặc cả thư mục dự án. Theo [hướng dẫn tác giả TMLR](https://jmlr.org/tmlr/author-guide.html), bài phải ẩn danh và tài liệu bổ sung tối đa 100 MB. Gói tái lập khoảng 69,72 MB. Bài có 9 trang nội dung, tài liệu tham khảo ở trang 10 và phụ lục A–D ở trang 11–12. Mốc 14 trang nội dung là mục tiêu biên tập nội bộ.

Trình kiểm tra ban đầu trích được 15 trang rỗng từ bản nháp Tectonic và báo vượt giới hạn. Lưu lại cấu trúc PDF bằng PyMuPDF giúp công cụ đọc được chữ. Nội dung văn bản và ảnh dựng của từng trang ở 144 dpi được so sánh trước và sau khi lưu. Dữ liệu cũ lấy từ 233 tệp khớp danh sách mã băm v6. Gói mới giữ các tệp đó trong thư mục archive. Phần mới nằm trong trial và analysis.

Theo [tiêu chí đánh giá TMLR](https://jmlr.org/tmlr/acceptance-criteria.html), tác giả cần giải thích rõ bằng chứng hỗ trợ từng kết luận và độc giả học được gì. Rủi ro phản biện còn lại là phạm vi mô hình một chiều và thiếu dữ liệu thực địa có nhãn. [Chính sách biên tập](https://jmlr.org/tmlr/editorial-policies.html) và hướng dẫn tác giả cần được đối chiếu trước khi gửi. Bài đã nêu việc AI hỗ trợ viết, phân tích và phản biện. Tác giả cần tự kiểm tra nội dung, hồ sơ OpenReview, danh sách tác giả, xung đột lợi ích, nguồn tài trợ và đề xuất biên tập viên. Chưa gửi bài hoặc tạo hồ sơ nộp.
