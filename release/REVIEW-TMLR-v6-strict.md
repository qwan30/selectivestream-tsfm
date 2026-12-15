# Phản biện TMLR vòng hai · Magnitude resolution in first-return forecasting

13/12/2026 · [PDF v6, 13 trang](first-return-v6/paper/manuscript.pdf) · [Protocol](first-return-v6/study/clipping/RESOLUTION.md) · [Kết quả tính độc lập](v6-audit/linear-population-check.json)

**Khuyến nghị cho tác giả — làm v7 có trọng tâm trước khi nộp.** Tôi nghiêng nhẹ về chấp nhận nếu đánh giá đúng phát biểu hẹp của v6. Nếu bài được đọc như một đề xuất dùng clipping cho dự báo có nhiễu, tôi sẽ yêu cầu sửa lớn và nghiêng về từ chối nếu không xử lý. Không có lỗi làm mất hiệu lực của phép kiểm định chính. Phát hiện quan trọng là một quy tắc tuyến tính dùng cùng thông tin cho MAE kỳ vọng thấp hơn clipping khoảng 6,12% trong chính mô hình liên tục có nhiễu của bài.

Lần đánh giá trước ưu tiên độ mạnh của đối chứng hai mức và khả năng tái lập. Đối chứng đó vẫn phù hợp để hỏi liệu có lợi ích khi vượt quá hai mức. Câu hỏi còn thiếu là dạng hiệu chỉnh liên tục nào đáng dùng khi có nhiễu. Đây là lý do thay đổi khuyến nghị trước khi nộp. Chưa thay đổi PDF, các tệp đóng gói hay protocol. Chưa nộp bài.

## 1. Phán quyết theo hai tiêu chí TMLR

| Tiêu chí | Nhận định của reviewer |
|---|---|
| Các phát biểu có bằng chứng chính xác và thuyết phục? | **Có, với phạm vi hẹp.** Phương trình (4) đúng cho oracle không nhiễu. Kết quả 10,6% đúng cho phép so sánh đã khóa với quy tắc hai mức đã fit. Chưa có căn cứ chọn clipping là quy tắc tốt nhất trong mô hình có nhiễu. |
| Có người đọc TMLR quan tâm và hiểu được điều rút ra? | **Có, ở mức sát ngưỡng.** Tách giá trị của việc nhớ dấu, nhớ nhóm độ lớn và nhớ độ lớn chi tiết là câu hỏi hữu ích. Giá trị phương pháp tăng rõ nếu chỉ ra khi nào nhiễu đảo thứ hạng. Thực nghiệm chính hiện rút gọn thành một bài toán quyết định vô hướng. |

[Tiêu chí TMLR](https://jmlr.org/tmlr/acceptance-criteria.html) và [hướng dẫn reviewer](https://jmlr.org/tmlr/reviewer-guide.html) đặt trọng tâm vào bằng chứng, khả năng truyền đạt và điều một bộ phận độc giả học được. Đóng góp nhỏ hoặc thiếu thành tích dẫn đầu benchmark tự thân chưa đủ để từ chối. Theo [chính sách biên tập](https://jmlr.org/tmlr/editorial-policies.html), bài vẫn có thể bị loại sớm nếu thiếu liên hệ với nghiên cứu học máy. Không có cơ sở gán xác suất reject cụ thể.

## 2. Phát hiện làm thay đổi quyết định

### So sánh công bằng ở cùng chi phí ABC

Xét đúng phân phối liên tục ở §3, bỏ làm tròn sáu chữ số. Dùng cùng neo b, cùng proxy X, cùng một tham số vô hướng cho mỗi quy tắc. Quy tắc tuyến tính dự báo b + αX. Clipping dự báo b + clip(X, −c, c). Cả hai đều dùng độ lớn liên tục. Tất cả kết quả ở mục này là **phân tích hậu nghiệm trên phân phối**, không có phép thử trên dữ liệu xác nhận. Không dùng p-value của v6 cho phép so sánh mới.

| Điều kiện | Chi phí ABC so với neo | MAE ABA tuyến tính | MAE ABA clipping | Tuyến tính trừ clipping |
|---|---:|---:|---:|---:|
| Oracle, biết A, không nhiễu, neo đúng | 0,035 | 0,188751 | **0,158641** | +0,030111 |
| Biết A, có nhiễu đích và neo như §3 | 0,035 | **0,225264** | 0,239608 | −0,014344 |
| Có nhiễu ở cả proxy, đích và neo như §3 | 0,035 | **0,227183** | 0,241995 | −0,014813 |
| Giữ c của v6 và ghép α với chi phí tổng thể của c | 0,03507404 | **0,226707** | 0,241556 | −0,014850 |

Dòng cuối giải quyết phản đối rằng việc hiệu chuẩn lại c có thể tạo ra chênh lệch. Ngay cả khi giữ nguyên c = 0,8113212848 của v6, thứ hạng vẫn vậy. Chi phí 0,03507404 là kỳ vọng theo mô hình của quy tắc đã fit. Bảng 1 ghi 0,03650 là trung bình thực hiện trên mẫu. Trộn hai cách tính sẽ làm phép so sánh thiếu công bằng.

**Cơ chế.** Khi không nhiễu, dự báo trùng đích cho tải nhỏ loại bỏ hết lỗi, còn mỗi đơn vị hiệu chỉnh trước khi chạm đích đều có cùng lợi ích. Khi có nhiễu, lợi ích biên của việc tiến sát tâm phân phối đích giảm về 0. Tuyến tính bớt dịch chuyển ở tải nhỏ và dịch chuyển nhiều hơn ở tải lớn. Dòng thứ hai cho thấy chỉ riêng nhiễu đích và neo đã đủ để đảo thứ hạng ở thiết lập này. Điều này phù hợp với (3). Chưa chứng minh tuyến tính tối ưu hoặc thắng trên mọi phân phối.

### Hai đường tính độc lập về cách tích phân

Đặt \(L=1.5\), \(A\sim U[-L,L]\), \(X=A+\epsilon\), \(\sigma_x=0.30/\sqrt{48}\), \(s^2=0.15^2+0.25^2/12\). Bốn chu kỳ đầy đủ làm mất phụ thuộc pha ở proxy trung bình. Với một thành viên, sai số đích trừ sai số neo là Gaussian độc lập với X, độ lệch chuẩn \(s=0.1664582\). Tương quan trong cặp vẫn quan trọng khi ước lượng khoảng tin cậy, còn kỳ vọng ở đây tính được từ phân phối biên.

Đặt \(F_s(u)=E|u+sZ|=2s\phi(u/s)+u[2\Phi(u/s)-1]\), với Z chuẩn tắc. Một nguyên hàm là \(J_s(u)=(u^2+s^2)[\Phi(u/s)-1/2]+us\phi(u/s)\). Ký hiệu \(\phi,\Phi\) ở đây là mật độ và hàm phân phối chuẩn.

1. **Tích phân theo sai số đo.** Trong miền bậc hai, chi phí là \(E[D^2]/12\) vì neo có sai số trung bình 0 và độc lập với D. Do đó \(\alpha=\sqrt{12h/(L^2/3+\sigma_x^2)}=0.7473978133\) ở \(h=0.035\). Với \(v^2=s^2+\alpha^2\sigma_x^2\), MAE tuyến tính là \(J_v((1-\alpha)L)/((1-\alpha)L)\). Với clipping, cố định \(\epsilon=e\), chia miền của A tại \(-c-e\) và \(c-e\), cắt hai điểm vào \([-L,L]\). Ở giữa, lỗi kỳ vọng bằng \(F_s(e)\). Hai biên dùng nguyên hàm \(J_s(A+c)\) và \(J_s(A-c)\). Tích phân thích nghi theo e, giải phương trình ngân sách cho c.
2. **Tích phân theo proxy quan sát.** Đổi biến sang \(x=X\) và \(z=(A-x)/\sigma_x\). Tích phân \(F_s(x+\sigma_x z-D(x))\) với mật độ \(\phi(z)/(2L)\) trên \(|x+\sigma_x z|\le L\). Dùng đối xứng, Gauss–Legendre 96 nút mỗi chiều trên từng khoảng, chia tại điểm gãy và biên hỗ trợ. Tính riêng chi phí ABC bằng \([J_s(W+D)-J_s(-W+D)-2J_s(W)]/(2W)\) với \(W=6\). Cách này giữ phép chập Gaussian ở biên của phân phối đều. Giải lại cả α và c theo chi phí đó.

Hai cách dùng cùng luật sinh và cùng công thức kỳ vọng chuẩn, thay đổi biến tích phân, cách giải ngân sách và phép cầu phương. Chênh lệch lớn nhất giữa hệ số, trần và hai kỳ vọng dưới \(4\times10^{-15}\) ở hai ngân sách chính. Cả hai cắt đuôi sai số lịch sử ở 12 độ lệch chuẩn. Cách một dùng xấp xỉ bậc hai cho ABC có nhiễu. Quy tắc tuyến tính có hỗ trợ không bị chặn khi X có nhiễu Gaussian. Có thể chặn bước tại 2 trong một protocol mới, vượt ngưỡng này đòi sai số đo hơn 26 độ lệch chuẩn ở hệ số chính.

Không nên coi sai khác số học rất nhỏ giữa hai cách là sai số thống kê. Bỏ làm tròn trên từng lịch sử làm X đổi tối đa \(10^{-6}\), neo và đích mỗi đại lượng đổi tối đa \(5\times10^{-7}\). Với hai quy tắc Lipschitz không quá 1 và tham số cố định, mỗi MAE thay đổi tối đa \(2\times10^{-6}\). Khoảng cách 0,01481 lớn hơn nhiều mức này.

## 3. Ba rủi ro được yêu cầu

### A. Dữ liệu thực và mức độ khái quát — rủi ro trung bình đến cao cho tiêu chí thứ hai

Phản đối mạnh nhất là người đọc có thể bỏ gần hết bối cảnh chuỗi thời gian mà kết quả vẫn nguyên vẹn. Trung bình 48 điểm trên đúng bốn chu kỳ cho một phép đo Gaussian vô hướng. Tag đã được chọn, cả hai đích xuất hiện đúng đỉnh, và pha jitter không làm bài toán khó hơn đối với các quy tắc đang xét. Hai mức 0,1 và 2 cách nhau khoảng 44 độ lệch chuẩn của proxy. Phần hai điểm là đối chứng dễ có chủ đích. Bài chưa đo khả năng tìm đúng ký ức khi cue mơ hồ, lịch sử thiếu hoặc thời điểm trở lại sai.

Phụ lục D trung thực khi loại 91 cửa sổ của cùng một deployment. [Kiểm tra nguồn](v6-audit/README.md) xác nhận thiếu liên kết giữa cue có trước KPI và nhãn tải độc lập. Ngay cả khi có nhãn của nhánh quan sát, cả hai đích phản thực cho cùng lịch sử vẫn không quan sát được trực tiếp. Thêm benchmark dự báo thông thường sẽ không tự giải quyết vấn đề đó.

**Nên sửa trước nộp.** Trình bày đóng góp dưới dạng đánh giá quyết định sau khi đã chọn tag. Nói rõ phần học nằm ở hiệu chuẩn, phần nào được cung cấp sẵn và điều có thể chuyển sang hệ thống khác. Thêm một kiểm tra phá giả định như sai thời điểm đỉnh nếu muốn nói về khả năng thích nghi chuỗi thời gian. Dữ liệu thực mới không bắt buộc cho phát biểu hẹp. [CEP](https://arxiv.org/abs/2506.14790v3) và [DynaME](https://arxiv.org/abs/2603.09062) là đối chiếu về vấn đề thích nghi, chưa thể dùng làm chứng cứ cho ưu thế trên hai nhánh phản thực.

### B. ABC dưới dịch chuyển — rủi ro thấp cho kết luận chính, cao cho bảo đảm triển khai

* **Điều kiện chính.** Clipping trừ hai mức có ΔABA −0,028537, CI 95% [−0,029135, −0,027939]. ΔABC −0,000548, CI 90% [−0,001153, +0,000058]. Khoảng còn cách biên gần nhất 0,003847. Hai cận trên 95% của chi phí là 0,03816 và 0,03880. Kết quả không sát biên. CI đi qua 0 nên chưa chứng minh clipping giảm ABC.
* **Theo nhóm.** Trong ô liên tục, 46,07% thành viên chạm trần. Chi phí clipping ở đó là 0,05812 so với 0,01803 dưới trần. ΔABA của hai nhóm là +0,01382 và −0,06473. Toàn bộ lợi ích ròng đến từ nhóm dưới trần. Mốc 0,05 chỉ áp dụng cho trung bình chung. Tương đương trung bình cho phép hai nhóm có chênh lệch trái dấu.
* **Thay tỷ trọng.** Thử nghiệm 75% là chuyển dịch của nguồn hai điểm. Clipping đạt 0,05151 với CI 95% [0,04845, 0,05458]. Khoảng đi qua 0,05. Chưa xác nhận đạt ngân sách hoặc vượt chắc chắn bằng khoảng này. Với trần đã fit 0,90788, tính gần đúng chi phí nhỏ và lớn lần lượt là 0,000990 và 0,068687 từ \(E[\min(X^2,c^2)]/12\) có điều kiện theo từng độ lớn. Nội suy cho ngưỡng khoảng 72,4%, phù hợp với con số 72,0% của quy tắc cố định lý tưởng ở trang 6. Đây là phép tính mô hình hậu nghiệm.
* **Thu hẹp tải mới.** Khi \(W=4\), cả ba quy tắc đều có cận dưới 95% trên 0,05 ở Bảng 4. Clipping đạt 0,05350 [0,05105, 0,05595]. Với c đã fit, tích phân cho 0,05261. Chi phí tăng vì đổi luật tải mới. Hiện tượng này ảnh hưởng cả sign.
* **Sai tâm.** Dịch tâm 0,15 làm X lệch 0,30. Lợi thế ABA giảm khoảng 78%, từ 0,02854 xuống 0,00632. Dấu chênh lệch còn giữ, độ lớn giảm xuống dưới mốc tham khảo 0,01. Mốc đó không phải tiêu chí đạt của ô dịch chuyển.

**Nên sửa trước nộp.** Nêu cả thất bại khi W = 4 ngay trong abstract vì đây là bằng chứng rõ hơn trường hợp 75%. Trang 6 đang so chênh lệch clipping với sign ở 60% với dung sai của một phép so sánh khác. Nên gọi đó là tham chiếu về độ lớn. Việc kiểm soát rủi ro có điều kiện như [Blot và cộng sự](https://proceedings.mlr.press/v258/blot25a.html) là một bài toán khác.

### C. Chỉ một lần hiệu chuẩn — rủi ro thấp đến trung bình

32.768 cặp hiệu chuẩn và 16.384 cặp kiểm tra riêng cho mỗi họ phân phối. Trên nguồn liên tục, CI 99% của chi phí tích phân clipping trừ hai mức trên tập kiểm tra là [−0,0001544, +0,0001104]. Đây là bằng chứng tốt rằng hai quy tắc đã fit có chi phí gần nhau. Tập 65.536 cặp đo sai số khi hai quy tắc ấy được cố định. Tăng số cặp đó không ước lượng được biến thiên giữa các lần fit.

Rủi ro còn lại là ngưỡng và tỷ lệ hai mức được chọn bằng mục tiêu proxy và lưới rời rạc. Kết quả nhạy số học trước đây về tối ưu hai mức [được lưu riêng](first-return-v6/review/noisy-sensitivity.json). Chênh lệch khoảng 0,00023 giữa hai cách chọn hai mức nhỏ so với hiệu ứng 0,02854. Đây là kiểm tra hậu nghiệm, không thay cho việc fit lại. Khi thay ngân sách chung trong phép tích phân từ 0,034 qua 0,035 đến 0,036, tuyến tính vẫn hơn clipping khoảng 0,0143–0,0153. Phép này kiểm tra độ nhạy với ngân sách, không đo biến thiên theo seed.

**Nên làm nếu v7 có thực nghiệm.** Khóa trước số lần hiệu chuẩn độc lập, kể cả cách xử lý mọi lần trượt kiểm tra. Báo phân bố ngưỡng, chi phí và ΔABA giữa các lần fit. Có thể tính rủi ro tổng thể theo tích phân trên mỗi bộ tham số để tách biến thiên hiệu chuẩn khỏi nhiễu lấy mẫu. Nếu dùng chung cặp đánh giá cho nhiều lần fit, phải giữ cấu trúc phụ thuộc chéo giữa lần fit và cặp.

## 4. Rà toàn văn và phụ lục

| Trang | Kết luận sau khi đọc |
|---|---|
| 1, abstract và §1 | Nêu đúng mức giảm tương đối và đối chứng. Nên đưa thất bại W = 4 vào abstract, đồng thời tách câu hỏi về độ phân giải khỏi việc chọn dạng hàm. |
| 2–3, §2 | (1) đúng với neo biết trước và mức bước bị chặn. Ví dụ 0,1 và 2 hợp lệ. (2) dùng được cho CDF liên tục đối xứng, gồm trường hợp có đoạn phẳng. (3) có điều kiện biết dấu. (4) dùng đúng dấu của điều kiện ngân sách và hệ số \(c^2/(96L)\). Giá trị 0,00456 chỉ áp dụng cho oracle. |
| 3–4, §3 | Cặp là đơn vị suy luận đúng. TOST và các điều kiện đồng thời là phép kiểm định giao của yêu cầu thành công. Phân biệt 0,035 là mục tiêu hiệu chuẩn, 0,045 là giới hạn kiểm tra, 0,05 là trần và ±0,005 là biên tương đương. Không tuyên bố đăng ký công khai. |
| 4–6, §4, Bảng 1–3, Hình 1 | Ưu thế của clipping so với hai mức đảo chiều ở nguồn hai điểm. Đường nối các điểm độc lập chỉ để hướng mắt. Hình và bảng đủ cho kết quả mô tả. Nên thêm quy tắc tuyến tính ở cùng chi phí. |
| 6–7, §5 và thư mục | Các giới hạn đã được viết rõ. Cần nói thêm rằng độ phân giải liên tục hữu ích ngay cả khi clipping thua tuyến tính. [Đối chiếu 13 trích dẫn](v6-audit/citation_crosscheck_2026-12-12.xlsx) trước đó ghi một khác biệt nhỏ về chữ đệm. |
| 8, A | Bảng 4 cho phép kiểm tra tất cả quy tắc, gồm thất bại ở W = 4. Cách tuyến tính hóa tỷ số theo nhóm hợp lý. Số thành viên không phải cỡ mẫu độc lập. |
| 9–11, B | Giữ nguyên lần sign trượt p = 0,0669 và lần tái lập đạt p = 0,000416. Không cộng hai lần thành một kiểm định duy nhất. B.2 đo fallback do tag mean bị loại. B.3 thay đổi đồng thời lịch huấn luyện và hiệu chuẩn. Quy tắc tag mean ở B cũng tuyến tính, nhưng khác nguồn và điểm vận hành. Chưa trả lời phép so sánh tuyến tính ở §3. |
| 12–13, C | Hệ số chuẩn hóa gradient (5) đúng. Các can thiệp lên gate không cô lập được nguyên nhân. Phân biệt strict wins và nửa điểm cho hòa. Phép ngoại suy sau ba quan sát đúng với nhiễu chia sẻ. Có thể rút ngắn phần thí nghiệm student để tập trung hơn vào câu hỏi chính. |
| 13, D | 91 cửa sổ dự kiến không tạo thành bằng chứng ngoài thực tế. Số sự kiện đủ điều kiện bằng 0. Giữ nguyên kết luận này. |

## 5. Quyết định v7 và điều kiện dừng

**Bản tối thiểu đáng làm trước nộp** gồm một phân tích tổng thể minh bạch như mục 2, một bảng cho thấy thứ hạng đảo khi có nhiễu, và chỉnh abstract, §1, §4–5 cho nhất quán. Ghi rõ đây là phân tích sau v6. Giữ nguyên giả thuyết, kết quả và ngưỡng v6. Không cần mở lại mẫu để xác lập một kết quả toán học về luật sinh đã biết.

**Bản thực nghiệm mạnh hơn** có thể khóa trước quy tắc tuyến tính, cách ghép chi phí, kiểm tra nhiều lần hiệu chuẩn và một giả định thời gian bị phá vỡ. Nếu muốn tuyên bố thắng trên dữ liệu mới, phải dùng các khối độc lập với mọi dữ liệu đã xem và quyết định trước phép kiểm định chính. Chưa có lý do tăng cỡ mẫu chỉ để làm p-value của câu hỏi v6 nhỏ hơn.

**Điều kiện dừng.** Người đọc phân biệt được giá trị của độ phân giải, dạng hàm nào thắng trong từng mô hình và điều gì làm ngân sách mất hiệu lực. Không phải chờ một bộ dữ liệu thực chưa đủ nhãn hay huấn luyện thêm GPU để nộp với phạm vi này.

## 6. Phạm vi kiểm chứng

Đã đọc PDF từ trang 1 đến 13, đối chiếu protocol, mã chấm điểm và cấu hình đã công bố. Bộ kiểm tra phân tích tám mục báo PASS. Phép tính mới chỉ dùng luật sinh và tham số đã công bố. Không đọc các mảng dự báo hoặc đích giữ kín cho phép so sánh mới, không tạo tập xác nhận, không fit lại trên dữ liệu đánh giá. [Biên bản tái lập v6](v6-audit/verification-v6-followup.json) thuộc lần kiểm tra trước. Kênh Antigravity MCP do dự án cấu hình không khả dụng trong lượt này, nên đây là phản biện của một reviewer mô phỏng. Hai đường tính là kiểm tra chéo số học. Tìm kiếm tài liệu có giới hạn truy cập ở một số chỉ mục, không đủ để xác nhận ưu tiên tuyệt đối về tính mới.
