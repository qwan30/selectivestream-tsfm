# Kế hoạch nâng bằng chứng cho bài báo SelectiveStream

**Cập nhật thực hiện ngày 08/12/2026.** Đã sửa bản thảo, kiểm lại số liệu lịch sử và hoàn thành pilot nguồn trên Colab (0,17 CU). Pilot trượt điều kiện mở rộng sang kiểu tải mới. Phép kiểm tiếp nối có giao thức riêng đã hoàn tất trên RTX 4050 cục bộ. Trên 2.048 cặp mới từ hai kiểu tải đã huấn luyện, tăng ngân sách giúp giảm lỗi so với lịch ngắn. Khi tải cũ quay lại, quy tắc dấu vẫn có MAE thấp hơn mô hình dài 0,0577. Khi tải mới xuất hiện, mô hình dài có MAE thấp hơn quy tắc dấu 0,0060. Quyết định là dừng tăng compute cho hai nguồn này. Phép thử chuyển sang kiểu tải mới ở phần đề xuất dưới đây chưa được kích hoạt. [Pilot nguồn](../../../results/first-return-transfer-v2/pilot-20261208/REPORT.md) · [Kết quả phép kiểm tiếp nối](../../../results/matched-budget-v1/REPORT.md)

**Ngày 07/12/2026 · Bản đề xuất nghiên cứu.** Bản thảo xuất phát là *What a streaming forecaster recalls at the first return*, PDF 13 trang ngày 04/12. Các ngưỡng mới, cỡ mẫu, ngân sách và tên đầu ra bên dưới là quyết định thiết kế đề xuất. Đăng ký giao thức ở giai đoạn 3 trước khi mở tập đánh giá mới. [Bản thảo](../../../paper/manuscript.pdf) · [Nguồn LaTeX](../../../paper/manuscript.tex)

**Câu hỏi chính.** Khi một dịch vụ báo hết bảo trì, ta biết tag nào sắp hoạt động nhưng chưa biết tải cũ có quay lại. Nếu đưa **một kiểu tải chưa dùng để huấn luyện** cho mô hình đã khóa cả trọng số lẫn mức dùng ký ức, liệu nó còn dự báo lần đầu tốt hơn quy tắc lưu một con số cho mỗi tag, trong cùng ngân sách tăng lỗi khi tải mới xuất hiện?

**Khuyến nghị.** Sửa và kiểm lại bản hiện tại, chạy đối chứng rẻ, rồi đầu tư Colab cho phép thử chuyển kiểu tải. Kết quả quyết định có viết bài về khả năng chuyển kiểu tải, tập trung giải thích cơ chế đọc ký ức hay mở rộng sang dịch vụ có nhật ký sự kiện.

**Mốc cần vượt.** Pilot ban đầu cho MAE lần quay lại 3,807 với utility gate và 3,761 với KD thông thường. Ở phiên bản sau, student 196 byte giảm MAE thêm khoảng 0,060 / 0,090 / 0,182 so với lookup đã hiệu chỉnh trên ba cấu hình tải. Mỗi cấu hình có 20 seed huấn luyện, 2.048 cặp đánh giá và mô hình riêng. Ba con số này là mức chênh **trong từng cấu hình** để thiết kế lần so mới. [Pilot](../../../results/pilot-v1/PILOT_REPORT.md) · [Bảng kết quả đầy đủ](../../../results/colab-ultra-v1/REPORT.md)

| Thứ tự | Việc phải quyết định | Sản phẩm để bàn giao |
|---|---|---|
| 1. Kiểm bản cuối | Tuyên bố nào tái lập được và cần sửa câu nào? | Bảng đối chiếu câu–bằng chứng, PDF đã sửa, danh mục hiện vật |
| 2. Đối chứng và pilot | Có tín hiệu đáng kiểm tra trên dữ liệu mới không? | Dự báo theo cặp, đường sai số ABA/ABC trên dev, chi phí đo thực tế |
| 3. Khóa thiết kế | Câu hỏi, mức cải thiện và tập đánh giá đã xác định chưa? | Giao thức, danh mục split, cấu hình, hash và đánh giá phương pháp |
| 4. Kiểm tra triển vọng | Mô hình đã khóa có thắng với kiểu tải giữ riêng không? | Dự báo bất biến, bảng so trực tiếp, kiểm tra chi phí suy luận |
| 5. Chọn nhánh | Đầu tư vào telemetry, làm rõ giới hạn hay kết thúc bằng kết quả chưa phân giải? | Một quyết định kèm số liệu và phạm vi kết luận |
| 6. Xuất bản | Người khác có dựng lại bảng chính và PDF cuối được không? | PDF, mã nguồn, gói tái lập, biên nhận độc lập, quyết định của tác giả |

## 1. Sửa bản hiện tại và bảo toàn bằng chứng

Thực hiện trên bản sao có phiên bản. Mã tính bảng hiện có nằm trong [paper/build_tables.py](../../../paper/build_tables.py). Mỗi sửa đổi liên quan đến số liệu phải đi từ nguồn sinh bảng đến PDF.

| Việc | Tiêu chí hoàn tất |
|---|---|
| [ ] Lập bảng kê cho đúng bản 13 trang | Ghi SHA-256 của PDF, TeX, hình, runner, kết quả và từng bảng. Audit cũ khớp 74 số ở **bản 11 trang**. Đối chiếu riêng các số mới của LoRA, stride, TiRex và số trang. [Audit cũ](../../../study/audit-2026-12-04/EXPERIMENT_AUDIT.md) |
| [ ] Sửa phép tính Bayes và giới hạn của nó | Với `d = dự báo − μ`, `a > 0` và `−6 < d < a`, đạo hàm đúng của rủi ro hỗn hợp là `−1/2 + d/12`. Mức tăng lỗi `13/9` áp dụng cho bài toán lý tưởng biết biên độ, bỏ nhiễu, hai nhánh đồng trọng số và chỉ tối ưu sai số tuyệt đối. Trình bày xu hướng của KD hữu hạn như quan sát thực nghiệm. |
| [ ] Xác định precision và thủ tục calibration | Log ghi T4 compute capability 7.5. Runner nạp FP32 và Chronos 2.3.2 tự bật BF16 từ capability 8.0. Kiểm tra trainer log hoặc metadata adapter, sửa cả abstract, bảng và caption theo điều xác minh được. Mô tả lần chạy cũ là chọn hệ số bằng cận bootstrap từng điểm trên 80 giá trị. Giữ kết quả đạt ngưỡng trên tập đánh giá. Tuyên bố bảo đảm hữu hạn mẫu cần một thủ tục kiểm soát việc chọn nhiều ứng viên có chứng minh riêng. [Runner](../../../colab/run_colab_ultra_v1.py) · [Chronos 2.3.2](https://github.com/amazon-science/chronos-forecasting/blob/v2.3.2/src/chronos/chronos2/pipeline.py#L255-L282) · [Learn Then Test](https://arxiv.org/abs/2110.01052) |
| [ ] Sửa diễn giải của bảng dạng xung | Stride 4 và 12 lần lượt dùng hệ số 0,175 và 0,150, mức tăng lỗi ABC là 0,039 và 0,029. Ghi lợi thế ABA của **hai cấu hình đã hiệu chỉnh**. Phép so riêng tại cùng hệ số và cùng mức rủi ro nằm ở giai đoạn 4. Ghi rõ các CI cũ lấy mẫu lại theo cặp sau khi trung bình hóa 20 seed huấn luyện. [Bảng nguồn](../../../paper/colab-ultra.tex) |
| [ ] Khôi phục khả năng chấm lại | Biên nhận ghi 240 checkpoint trên Colab. Tìm trên Drive và bản sao cục bộ, so digest với lock của từng file. Nếu có trọng số đúng, tái dựng dự báo của thí nghiệm đã công bố và đánh dấu rõ ngày tái dựng. Nếu chỉ còn bảng tổng hợp, ghi đúng mức tái lập; một lần huấn luyện mới phải có mã lần lặp riêng. [Lock](../../../results/colab-ultra-v1/lock.json) · [Biên nhận](../../../results/colab-ultra-v1/colab_compute_receipt.json) |
| [ ] Khép đúng phạm vi dữ liệu | Giữ kết luận âm của utility gate trên 48 cặp calibration. Ghi ETTh1 và Bitbrains là các mốc dự báo công khai. Hồ sơ `confirmation-v1` thuộc signed KD và lookup đời trước, có dự báo phần hai ký ức nhưng thiếu cam kết chung cho ba bộ. Giữ trạng thái đã đóng, chưa chấm. [Hồ sơ đóng](../../../study/replica-control/forecasting-closure.md) · [Kết quả pilot](../../../results/pilot-v1/PILOT_REPORT.md) |

**Điểm có thể kết thúc sớm.** Nếu mục tiêu là một bài chẩn đoán có thể tái lập, giai đoạn 1, đối chứng CPU ở giai đoạn 2 và giai đoạn 6 đã tạo thành một phương án hoàn chỉnh. Đích khoa học của phương án này là tách *lưu được thông tin* khỏi *dùng thông tin đúng thời điểm*.

## 2. Chạy đối chứng rẻ và đo giá trị của việc học

**Thiết kế chung.** Với cùng lịch sử và cùng tag báo trước, mỗi phương pháp phải phát đúng một dự báo ở mốc kết thúc bảo trì. Chấm chính dự báo đó trên hai tương lai khả dĩ. **ABA** là tải cũ quay lại; **ABC** là tải mới xuất hiện dưới cùng tag. Tách hai MAE. Bình quân hai nhánh sẽ che đi cái giá phải trả cho việc nhớ mạnh hơn.

| Phương pháp | Cách triển khai ở lần dự báo đầu | Câu hỏi được trả lời |
|---|---|---|
| Dự báo nền dùng chung | Lấy trung bình 12 quan sát bảo trì cuối; dùng cả cửa sổ khả dụng nếu ngắn hơn. Chỉ ghi nhận biến thể khác trên dev. | Mọi phép hiệu chỉnh bắt đầu từ cùng một giá trị và có cùng thông tin. |
| Nhớ dấu theo tag | Trong lịch sử, lấy trung bình độ lệch của tag so với mốc 8 của mô phỏng. Cộng vào dự báo nền một lượng cố định `c` theo dấu; quy ước dấu của 0 bằng 0. | Chỉ biết tải cũ cao hay thấp đã đủ chưa? |
| Nhớ trung bình theo tag | Lưu tổng và số lượng theo tag. Cộng `k × độ lệch trung bình` vào cùng dự báo nền; khóa `k` từ dữ liệu nguồn. | Độ lớn tải có cải thiện dự báo ngoài thông tin dấu không? |
| Lookup cosine và các mốc đã công bố | Giữ nguyên phiên bản gốc để nối với paper. Báo thêm biến thể cùng dự báo nền khi so riêng cơ chế bộ nhớ. | Bao nhiêu lợi thế đến từ giả định pha và lựa chọn dự báo nền? |
| Student học độ dịch dự báo | Phép so chính dùng phần hiệu chỉnh bộ nhớ đã học cộng vào cùng dự báo nền. Báo thêm hệ thống nguyên bản dùng đầu dự báo nền đã học. | Bộ nhớ học được có lợi thế riêng không? Toàn hệ thống đạt kết quả nào khi triển khai? |
| Student cùng kiến trúc, học trực tiếp | Dùng cùng đầu vào, số tham số và ngân sách huấn luyện. Trên tập train có nhãn, dạy đầu nhớ dự đoán độ lệch ABA quan sát được ở mốc quay lại. Công khai việc dùng nhãn nhánh khi train. | Trong mô phỏng có nhãn huấn luyện, teacher Chronos-2 và LoRA bổ sung gì so với học trực tiếp? |

**Kiểm tra giải tích trước khi chạy.** Trong mô hình không nhiễu, với dấu đúng, biên độ tuyệt đối ít nhất 2 và `0 ≤ c ≤ 2`, quy tắc nhớ dấu giảm lỗi ABA đúng `c` và tăng lỗi ABC kỳ vọng `c²/12` so với mức nền thật. Ví dụ `c = 0,7` cho 0,700 và khoảng 0,041. Đây là giá trị để kiểm tra máy chấm ở trường hợp lý tưởng. Trên dữ liệu nhiễu, tất cả phương pháp phải dùng mốc nền và dự báo thật. Kết quả xếp đúng 100% các cặp đã được dựng trái dấu chỉ là chỉ số phụ. [Bộ sinh hiện tại](../../../colab/run_colab_ultra_v1.py)

- [ ] Trên CPU, dùng các cặp dev mới có ghi nguồn seed. Kiểm trường hợp không dùng ký ức, dấu bị tráo và biên độ không nhiễu. Kiểm hai nhánh dùng cùng forecast ID. Đổi thứ tự dòng phải cho cùng kết quả.
- [ ] Dùng một pilot GPU nhỏ trên **hai cấu hình cosine nguồn** cho câu hỏi chính. Mốc khởi đầu đề xuất là 3 seed huấn luyện, 320 cặp train và 256 cặp dev mỗi cấu hình. Lưu dự báo theo cặp của từng phương pháp, thời gian, VRAM, CU thực và độ phân tán của chênh lệch MAE.
- [ ] Chọn tiếp nếu đối chứng và student đều chạy đúng, hiệu quả dự kiến có thể phân biệt ở cỡ mẫu khả thi và mức lỗi ABC còn trong vùng cho phép. Nếu quy tắc rẻ ngang hoặc hơn trên dev, ưu tiên nhánh chẩn đoán. Có thể giữ **một** phép kiểm chuyển kiểu đã khóa trước để xác định liệu thứ hạng có đảo, nếu độ chính xác dự kiến đủ. Nếu trục trặc ở pipeline, sửa trên dev trước khi đặt seed đánh giá.

## 3. Khóa phép thử “kiểu tải mới”

**Điểm dễ hiểu nhầm.** `aligned` và `phase_jitter` đều là cosine, còn `bursty_duty` thay dạng sóng. Do đó phép chuyển **hai cosine → xung** là phép thử chính. Hai chiều giữ riêng cosine giúp đo độ nhạy với căn pha. Cả ba cấu hình đã được nhóm nghiên cứu xem ở bài cũ. “Mới” ở đây nghĩa là **được giữ ngoài huấn luyện và chọn hệ số của mô hình đang thử**. Một họ thứ tư giữ kín từ đầu sẽ cho bằng chứng mạnh hơn.

| Lần kiểm tra | Dữ liệu huấn luyện, chọn mô hình và hệ số | Dữ liệu chỉ dùng để chấm | Vai trò |
|---|---|---|---|
| 1 | Cosine thẳng pha + cosine lệch pha | Xung lệch pha | So sánh chính đã định trước |
| 2 | Cosine thẳng pha + xung lệch pha | Cosine lệch pha | Phân tích phụ |
| 3 | Cosine lệch pha + xung lệch pha | Cosine thẳng pha | Phân tích phụ |
| 4, có điều kiện | Ba cấu hình đã công bố; cùng quy tắc fit và hiệu chỉnh | Một họ mới, ví dụ tải bậc thang với thời gian giữ mức thay đổi. Khóa bộ sinh và dải tham số trước khi xem kết quả mới. | Kiểm tra mở rộng; báo riêng với lần 1 |

- [ ] Mỗi lần kiểm tra có **một quy trình dùng chung cho hai cấu hình nguồn**: một teacher nếu có, một student cho mỗi seed, một hệ số cho mỗi phương pháp dùng xuyên suốt các mẫu đích. Tách nhóm seed nền giữa train, dev, chọn hệ số, kiểm hệ số và đánh giá. Các biến thể phát sinh từ cùng một seed đi cùng split. Giữ seed đánh giá tách cả các lần kiểm tra để đơn giản hóa suy luận. So danh mục với các lần chạy cũ trước khi sinh dữ liệu. Ghi riêng họ dạng sóng từng được người thiết kế xem.
- [ ] Chọn ứng viên baseline mạnh nhất trong nhớ dấu, nhớ trung bình và lookup cùng mốc nền bằng dữ liệu nguồn. Cùng quy tắc cho mọi phương pháp: ưu tiên MAE ABA thấp nhất trong các cấu hình đạt tiêu chí ABC ở dữ liệu chọn hệ số; nếu bằng nhau, lấy mức hiệu chỉnh nhỏ hơn. Khóa cả danh tính baseline, lưới hệ số gồm 0, hệ số được chọn, phép chuẩn hóa và checkpoint. Công bố điểm của từng baseline.
- [ ] Đề xuất dùng cận bootstrap trên một phía 99% của ΔABC ≤ +0,045 ở bước chọn hệ số trên nguồn. Dùng một tập nguồn **kiểm hệ số** độc lập để kiểm lại đúng một cấu hình vừa chọn của mỗi phương pháp với cùng tiêu chí. Khi tập chọn không có ứng viên đạt, hoặc cấu hình đã chọn trượt ở tập kiểm, trả về mức hiệu chỉnh 0. Quy ước này đưa mọi phương pháp về đúng dự báo nền dùng chung. Tập đích chỉ phục vụ đánh giá cuối. Gọi kết quả là kiểm soát rủi ro thực nghiệm. Muốn phát biểu bảo đảm hữu hạn mẫu, cần chỉ rõ giả định, phương pháp suy luận và cách kiểm soát toàn bộ phép chọn. Áp dụng bảo đảm sang phân bố đích cần thêm giả định về chuyển miền.
- [ ] Từ pilot, ước lượng độ lệch chuẩn của **chênh lệch theo cặp** và mô phỏng độ chính xác cho cả ABA lẫn ABC. Điểm xuất phát để tính chi phí là 5 seed huấn luyện, 1.280 cặp train mỗi cấu hình nguồn, 1.024 cặp chọn và 1.024 cặp kiểm hệ số trên hỗn hợp nguồn cân bằng, 2.048 cặp đánh giá mỗi lần. Chốt cỡ mẫu bằng kết quả pilot và ngân sách trước khi chạy; không tăng mẫu sau khi thấy điểm đánh giá.
- [ ] Ghi phiên bản dữ liệu, bộ sinh, môi trường, precision thật, seed, thước đo, ngưỡng, cách xử lý dự báo thiếu, thứ tự ưu tiên và quy tắc dừng vào một bản đăng ký có dấu thời gian. Khóa cấu hình của **cả ba** lần kiểm tra trước khi xem điểm của lần đầu. Nhờ người hoặc phiên phản biện độc lập kiểm thiết kế so với hash này.

### Thước đo và quyết định chính

Mọi `Δ` dưới đây là MAE của phương pháp bên trái trừ MAE của phương pháp đối chiếu, tính trên cùng thành viên và cùng cặp. Giá trị âm là cải thiện. Bảng dưới là đề xuất cho đơn vị tải của mô phỏng.

| Điều kiện để kết luận student có lợi thế | Quy tắc đề xuất |
|---|---|
| Cải thiện đủ lớn so với chế độ bỏ ký ức | ΔABA so với dự báo nền ≤ −0,20 và cận trên CI 95% < 0. Đây là mốc cải thiện của nghiên cứu cũ. |
| Giữ giới hạn thiệt hại với tải mới | Cận trên CI 95% của ΔABC so với cùng dự báo nền ≤ +0,05 cho student và baseline đem so. |
| Thắng đối chứng mạnh nhất đã khóa | Cận trên CI 95% của ΔABA student trừ baseline ≤ −0,05. Mức 0,05 này là **đề xuất mới về lợi ích ABA**, cần biện minh trên dev trước khi đăng ký. |
| So ở mức rủi ro tương đương về mặt sử dụng | Cận trên CI 95% của ΔABC student trừ baseline ≤ +0,01. Đây là biên tăng thêm đề xuất; công bố hai MAE ABC và toàn bộ đường đánh đổi trên dev để người đọc thấy cái giá của lợi ích ABA. |

Lần kiểm tra 1 chỉ đạt khi thỏa **đồng thời** bốn điều kiện. Nếu baseline quay về hệ số 0 thì ghi rõ. Tính sai số cho hai thành viên, trung bình trong cặp, rồi trung bình qua các checkpoint đã định. Bootstrap 10.000 lần theo cặp để có CI có điều kiện trên các checkpoint này. Báo thêm từng seed và độ phân tán giữa seed. Các lần 2–3 và ablation mang tính mô tả; nếu nâng thành nhiều tuyên bố xác nhận riêng, đăng ký hiệu chỉnh đa kiểm định trước. CI cắt ngưỡng là kết quả **chưa phân giải**. Kết luận tương đương cần một kiểm định tương đương riêng.

## 4. Chạy trên Colab và lưu đủ để tái lập

**Cấu trúc bàn giao đề xuất.** Ghi mục tiêu, tiêu chí, split và hash giao thức vào `study/first-return-transfer-v2/PROTOCOL.md` và `freeze.json` cùng thư mục. Lưu mỗi lần chạy dưới `results/first-return-transfer-v2/<run_id>/` với `manifest.json`, `predictions.parquet`, `metrics.json` và `compute_receipt.json`. Mỗi run mới có mã riêng, bao gồm lần lặp để phục hồi kết quả. Dùng runner cũ làm tham chiếu cho bộ sinh, kiến trúc và phép so ghép cặp. Khi sửa bảng, đọc snapshot kết quả đã khóa.

- [ ] Tách công đoạn fit, chọn hệ số, dự báo và chấm. Worker dự báo chỉ nhận checkpoint, tag sẵn có và prefix. Với mỗi split đánh giá, lưu đủ dự báo của mọi phương pháp, kiểm số dòng, ID trùng/thiếu và giá trị hữu hạn, ghi hash rồi mới cho scorer đọc nhãn. Chấm mọi cặp đã đăng ký. Sự cố giữa chừng phải giữ lại hiện vật và biên nhận lỗi.
- [ ] Mỗi run ghi một mã riêng. Trong gói xuất, lưu manifest, config, hash mã/model, phiên bản thư viện, GPU/CPU/TPU thực nhận, precision, log, checkpoint, adapter, hệ số, dữ liệu cần thiết hoặc chương trình tái tạo, dự báo thô và kết quả. Dự báo tối thiểu có `run_id, split, regime, pair_id, member, origin_id, method, model_seed, prediction`. Tách khóa `origin_id → ABA/ABC` khỏi đầu vào dự báo. Đồng bộ Drive và kiểm digest trên bản tải về trước khi giải phóng runtime.
- [ ] Để tách tác dụng của stride, so 4 với 12 ở cùng hệ số đã định, rồi tại điểm rủi ro được ghép trên nguồn. Để tách tác dụng của teacher, so supervised trực tiếp, teacher đóng băng và teacher dùng LoRA với cùng student, dữ liệu và ngân sách tinh chỉnh. Chạy trước trên dev; nếu đưa vào đánh giá cuối thì khóa mọi biến thể trước khi mở nhãn.
- [ ] Kiểm cơ chế với hai tình huống đã định trước trên dev: các cặp có **cùng dấu nhưng biên độ khác nhau**, và nhiễu riêng từng bước sau chuyển trạng thái. Tình huống đầu kiểm năng lực nhớ biên độ; tình huống sau kiểm độ nhạy của kết quả sau ba quan sát vì bộ sinh cũ dùng chung một mẫu nhiễu cho bốn thời điểm. Công bố chúng là phân tích phụ.
- [ ] Đo chi phí inference một luồng trên cùng CPU, cùng độ dài lịch sử và cùng phần làm nóng. Báo trung vị/p95 thời gian mỗi bước, số tham số, byte trạng thái có thể tuần tự hóa và bộ nhớ tăng thêm của dự báo nền. Con số 196 byte trong bài cũ chỉ đếm trạng thái student. Tách chi phí huấn luyện teacher khỏi chi phí vận hành student.

### Phân bổ tài nguyên hiện có

| Tài nguyên | Việc nên giao | Quy tắc chi |
|---|---|---|
| CPU máy cá nhân hoặc CPU Colab | Đối chứng dấu/trung bình, kiểm scorer, bootstrap theo lô, replay và dựng PDF | Ưu tiên máy sẵn có. Chỉ bật High-RAM nếu đo thấy áp lực bộ nhớ. |
| RTX 4050 sẵn có và GPU Colab | Kiểm đường chạy một batch, huấn luyện student/teacher và so throughput. Bắt đầu từ T4 hoặc L4 khả dụng. | **Tối đa 50 CU** cho pilot tất cả tác vụ. Đo CU/cấu hình hoàn tất, kể cả khởi tạo và phiên lỗi. |
| GPU cho ba lần kiểm tra | Cache teacher của hai nguồn theo từng lần kiểm tra; tái sử dụng giữa các seed student trong cùng lần. Đo A100/H100 nếu thời gian hoặc bộ nhớ của teacher là nút thắt. | Đề xuất tối đa **200 CU bổ sung** cho nghiên cứu chính sau pilot. Dự toán bằng chi phí pilot × số cấu hình, cộng 20% dự phòng trong trần. Nếu vượt, giảm ablation phụ trước khi khóa giao thức. |
| TPU Colab | Có thể thử nếu adapter huấn luyện hỗ trợ XLA và phần teacher đủ lớn. Trước hết đối chiếu dự báo, metric và CU mỗi cấu hình trên cùng một lô nhỏ. | Tính lần thử vào ngân sách pilot hoặc nhánh mở rộng. Dùng tiếp nếu thời gian hay CU tiết kiệm bù được công chuyển backend. |
| Drive, Gemini Deep Research và NotebookLM | Drive giữ gói kết quả có hash. Deep Research tìm đối chứng gần nhất, bắt đầu từ DynaME. NotebookLM truy nguồn từng câu abstract về bảng hoặc bài gốc. Tác giả đối chiếu trực tiếp các nguồn chính. | Sử dụng quyền lợi hiện có, ghi rõ đóng góp của công cụ AI. Không tính nhận xét AI là đánh giá của chuyên gia con người. [DynaME](https://doi.org/10.1145/3774904.3792731) · [Google Deep Research](https://support.google.com/gemini/answer/15719111?hl=vi) |
| Nhánh mở rộng có kết quả pilot phù hợp | Họ thứ tư giữ kín hoặc telemetry có cue thực, ưu tiên nguồn độc lập. | Đề xuất thêm tối đa **300 CU** sau khi chốt nguồn và cỡ mẫu. Tổng trần ba đợt là **550 CU**; phần còn lại của hơn 2.000 CU để dành cho câu hỏi tiếp theo. |

Cả ba mức là trần quản lý, không phải định giá của Google. Phiên T4 ngày 04/12 đã dùng **29,08 CU cho cả phiên**, gồm công việc benchmark và dọn phiên cũ. Mỗi đợt mới cần ghi số dư đầu/cuối, thời gian làm việc, checkpoint đã xuất và trạng thái runtime sau khi tắt. [Biên nhận phiên trước](../../../results/colab-ultra-v1/colab_compute_receipt.json) · [Colab FAQ](https://research.google.com/colaboratory/faq.html)

## 5. Chọn hướng theo kết quả

| Quan sát sau khi mở kết quả | Hướng đi và kết luận được phép đưa vào paper |
|---|---|
| Student vượt các ngưỡng trên lần chính | Viết bài về khả năng chuyển từ hai chế độ cosine sang tải dạng xung sau khi khóa mô hình. Báo cả hai chiều phụ, kể cả chiều thất bại. Ưu tiên họ thứ tư hoặc một nguồn telemetry có cue trước mốc dự báo. |
| Quy tắc vài byte đạt kết quả tương đương về mặt mô tả hoặc tốt hơn | Chuyển trọng tâm sang **khi nào bộ nhớ phức tạp đáng giá**. Trình bày đường đánh đổi của quy tắc nhớ dấu, điều kiện làm nó thành công, pilot utility gate thất bại, phép ép mở cổng và thay trạng thái nhớ. Tình huống cùng dấu, khác biên độ giúp xác định giới hạn của quy tắc đơn giản. |
| Student tăng lỗi ABC quá mức, hoặc CI chưa phân giải | Công bố đúng độ bất định và cấu hình đạt/trượt. Nếu giả thuyết tiếp theo là hiệu chỉnh bị lệch khi đổi miền, thiết kế nghiên cứu mới về hiệu chỉnh nguồn–đích trên họ dữ liệu mới. Mọi thử nghiệm lại sau khi nhìn kết quả thuộc vòng khám phá tiếp theo. |
| Dữ liệu thực có cue đáng tin và đủ đơn vị độc lập | Thực hiện kiểm tra ngoài mô phỏng như dưới đây. Nếu chỉ có một deployment, mô tả kết quả như một nghiên cứu trường hợp. |

**Hai lối sang dữ liệu thực.**

1. **Trace có lịch sự kiện.** Khảo sát catalog như Google cluster traces. Kiểm tra bằng một bảng sự kiện nhỏ xem tag, timestamp thông báo và lịch sử trước mốc có thực sự quan sát được, có thể nối với telemetry và có đủ lần tái xuất. Chốt tiêu chí trên phần dev, trích sự kiện theo thời gian rồi giữ riêng dịch vụ hoặc deployment cùng một khoảng tương lai. So với dự báo gần nhất, theo mùa và nhớ trung bình theo tag. Nếu log chỉ có tương lai đã xảy ra, chấm MAE tại sự kiện quan sát được; chỉ chia theo tải quay lại/tải mới khi có nhãn độc lập, và không dựng nhánh phản thực còn thiếu từ tương lai. Unit thống kê là deployment hoặc cụm dịch vụ độc lập; báo số cụm và sai số ở đơn vị vận hành thật. [Danh mục Google cluster traces](https://github.com/google/cluster-data)
2. **Phép đo có kiểm soát khi trace thiếu cue.** Dùng một testbed như Online Boutique trên hạ tầng sẵn có, phát lịch nghỉ và tái khởi động tải. Ghi cue trước thời điểm dự báo; bộ điều phối chọn tải cũ hoặc tải mới độc lập với đầu vào mô hình. Công bố lịch điều phối, số lượt lặp và telemetry đo được. Chọn một dịch vụ hoặc lịch tải chưa dùng để phát triển làm tập đánh giá. Báo đây là tải được điều khiển trên phần mềm thực. [Online Boutique](https://github.com/GoogleCloudPlatform/microservices-demo)

Với cả hai lối, nối các đơn vị đo bằng chuẩn hóa chỉ fit trên nguồn hoặc prefix. Chốt biên sai số mới theo ý nghĩa vận hành trên dev. Mốc `+0,05` của mô phỏng không có đơn vị chuyển đổi trực tiếp sang request/giây hay phần trăm CPU. Nếu thiếu nguồn phù hợp, phát hành bài trong phạm vi mô phỏng và báo minh bạch giới hạn dữ liệu ngoài.

## 6. Từ bảng số liệu đến bản gửi phản biện

- [ ] **Bảng chính** có ABA, ABC, chênh lệch ghép cặp với baseline mạnh nhất, CI, cỡ mẫu và mức dùng bộ nhớ. **Hình chính** thể hiện quan hệ lợi ích ABA–chi phí ABC; đánh dấu điểm đã khóa và phân biệt đường trên dev với điểm đánh giá cuối. Phụ lục gồm kết quả từng seed, stride cùng hệ số, baseline gốc, đối chứng trực tiếp, thời gian và CU.
- [ ] **Bản thảo** mở bằng câu hỏi tại lần dự báo đầu tiên. Phương pháp mô tả thông tin thực có trước mốc đó. Kết quả tách pilot, khám phá và phép thử đã khóa. Thảo luận cả nhánh thất bại, tính nhân tạo của ghép trái dấu, số họ tải, khả năng trùng dữ liệu pretraining và phạm vi của CI. Rà các bài gần nhất và đối chiếu phát biểu về tính mới với nguồn gốc.
- [ ] **Gói tái lập** phải cho một máy CPU sạch dựng bảng chính từ dự báo đã xuất mà không tải teacher hay train lại. Sau đó dựng PDF từ cùng snapshot, kiểm mỗi số trong abstract/caption, trang, hình, nguồn trích, giấy phép phân phối và yêu cầu ẩn danh của venue tác giả chọn. Gói huấn luyện ghi riêng chi phí, phiên bản và các bước sinh lại checkpoint.
- [ ] **Điểm hoàn tất.** Một người hoặc phiên độc lập chỉ nhận PDF và gói tái lập, dựng lại các số đến độ chính xác đã công bố, ghi hash, chênh lệch và giới hạn chưa kiểm được. Đánh dấu rõ vai trò AI nếu có. Tác giả duyệt bản cuối, chọn venue và quyết định gửi.

**Thứ tự bắt đầu.** Ngày làm việc đầu dành cho giai đoạn 1 và đối chứng CPU. Phiên Colab đầu tiên phục vụ pilot giai đoạn 2. Cuối pilot cần có ba thứ để quyết định có chi tiếp: bảng so student với quy tắc rẻ, độ chính xác thống kê dự kiến và CU đo trên cấu hình thật. Thời gian cho nghiên cứu chính lấy từ phép đo này.
