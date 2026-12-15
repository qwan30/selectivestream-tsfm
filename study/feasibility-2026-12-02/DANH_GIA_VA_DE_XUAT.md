# Đánh giá SelectiveStream và quyết định đầu tư
Ngày 02/12/2026 · Nguồn nội bộ là bản thảo *What a streaming forecaster recalls at the first return* trong workspace research-paper-2.

**Cập nhật theo mục tiêu của tác giả.** Ưu tiên hiện tại là vượt phương pháp đã công bố trong so sánh trực tiếp và tái lập được. Thiết kế nghiên cứu chính chuyển sang cấp sẵn replica trên toàn trace, với compute theo yêu cầu thực nghiệm. Phép đếm sau khoảng im lặng và dự toán pilot bên dưới ghi lại bước thăm dò ban đầu. [Thiết kế chính, điểm FeMux đã tính lại và nhu cầu compute](PIPELINE_BENCHMARK.md)

## Trần công bố của bản hiện tại

Mình sẽ giữ bài hiện tại như một nghiên cứu chẩn đoán và dùng nó làm cơ sở cho một nghiên cứu hệ thống. Sau khi hoàn tất kết quả xác nhận và dựng đủ bản thảo, preprint hoặc workshop chuyên về dự báo chuỗi thời gian là đích gần hợp lý. Một bài Q2 ứng dụng cần cho thấy khi nào phát hiện trên dữ liệu tổng hợp thay đổi một quyết định thật. Q1 hệ thống là mục tiêu xa hơn nếu lợi ích giữ được trên một nhà cung cấp khác, trước đối chứng hiện đại và trên cụm chạy thật. Đây là đánh giá chuyên môn về bài này ở thời điểm khảo sát.

| Bằng chứng đã có | Kết luận có thể bảo vệ |
|---|---|
| 48 cặp calibration, 3 checkpoint. Thêm giám sát utility làm MAE lần quay lại tăng 0,0460 so với chưng cất thông thường (KD), CI 95% từ +0,0314 đến +0,0606. | Giả thuyết huấn luyện gate ban đầu thất bại trong thiết kế đã đăng ký. Mở hoàn toàn gate vẫn chỉ phục hồi một phần nhỏ chênh lệch biên độ. [Pilot](../../results/pilot-v1/PILOT_REPORT.md) |
| 1.024 cặp dev khác. MAE quay lại lần đầu là 3,9965 với KD gốc, 3,6911 với KD có hiệu chỉnh có dấu và 3,6570 với quy tắc hai ô nhớ. Chênh KD có hiệu chỉnh trừ quy tắc là +0,0341 [0,0228, 0,0452]. | Quy tắc nhẹ hơn thắng trong họ có nhãn chế độ và có pha đã biết. Quy tắc dùng 32 byte trạng thái tuần tự hóa trên mỗi luồng, mô hình dùng 196 byte, chưa tính trọng số chung và runtime. [So sánh ghép cặp](../../results/kd-lookup-v1/REPORT.md) |
| Trên chính tập dev đó, quay pha lịch sử ba bước làm chênh lệch trên thành −0,0635 [−0,0747, −0,0526]. Bỏ tín hiệu chọn ký ức khiến readout có dấu đóng lại và quy tắc trở về lấy giá trị cuối. | Cách thu thập tín hiệu có thể quyết định thứ hạng. Các phép nhiễu này dùng lại dữ liệu đã xem. [Độ nhạy theo pha và tín hiệu](../../results/assumptions-dev/REPORT.md) |
| ETTh1 cho thứ hạng CEP tốt hơn TimeMixer ở cả hai horizon trong cấu hình đã chạy. Chronos-2 trên Bitbrains đạt MASE 0,93095932 so với 0,93095936 đã công bố. | Đây là bằng chứng về tái lập đối chứng. Hai benchmark thiếu mốc quay lại có nhãn để đo trực tiếp giá trị của bộ nhớ. [ETTh1](../../results/benchmark-ett/summary.json) · [Bitbrains](../../results/benchmark-gift/Chronos-2.scores.json) |
| Bản thảo tham chiếu các phần LaTeX được sinh từ kết quả. Trong thư mục confirmation-v1/run mình thấy thiết kế và dự báo two.csv nhưng chưa thấy result.json mà trình dựng bảng yêu cầu. | Chưa đủ căn cứ để khẳng định giả thuyết xác nhận đạt trên holdout hoặc trích MAE thực đo trên RobotShop. Kể cả khi có đầy đủ, các đoạn RobotShop đến từ một deployment duy nhất. [Bản thảo](../../paper/manuscript.tex) · [Quy tắc xác nhận](../../confirmation/PROTOCOL.md) · [Trình dựng bảng](../../paper/build_tables.py) |

## Một ý tưởng nên thử

**Sau phút có request đầu tiên, lịch sử của chính hàm có giúp biết nên cấp thêm bao nhiêu replica cho năm phút tiếp theo?** Người dùng trực tiếp là nhóm vận hành nền tảng serverless. Quyết định xảy ra cuối phút đã quan sát, sau ít nhất 10 phút không có request. Tác động sớm nhất chỉ đến các request tiếp theo sau khi replica sẵn sàng. Chỉ cần biết ID hàm và số request đến thời điểm quyết định. Khoảng im lặng là sự kiện quan sát được, chưa đủ để kết luận có bảo trì, cold start hay một chế độ cũ thực sự quay lại.

Mỗi hàm lưu một số đợt trước, gồm độ dài khoảng im lặng, số request trong phút đầu và tải trong năm phút sau. Nhánh nền dự báo từ tín hiệu gần và lịch theo giờ. Nhánh nhớ truy xuất các đợt trước của cùng hàm có số request đầu và độ dài im lặng tương tự. Hệ số trộn phụ thuộc vào lượng lịch sử và sai số ở các đợt đã kết thúc. Khi thiếu lịch sử, chính sách dùng nhánh nền. Các đặc trưng, ngân sách bộ nhớ, hệ số trộn và quy tắc đổi dự báo sang số replica được khóa trên dev trước khi đánh giá. Thuật toán có thể chạy bằng thống kê, hồi quy nhẹ hoặc cây tăng cường trên CPU.

**Giả thuyết có thể bác bỏ.** Với cùng giới hạn replica-giây và độ trễ khởi động thực đo, dùng lịch sử từng đợt giúp giảm tỷ lệ request trễ hạn trong năm phút sau mốc so với đối chứng tốt nhất. Null thực tế là bộ autoscale phản ứng đã theo kịp, hoặc phút đầu và giờ trong ngày đã chứa hết thông tin cần thiết. Hạ MAE mà không cải thiện chỉ số phục vụ sẽ chỉ hỗ trợ một kết luận về dự báo.

## Những công trình quyết định độ mới

| Công trình | Điều đã làm và hàm ý cho nghiên cứu này |
|---|---|
| Mampage, Karunasekera & Buyya, FGCS 2025 | Nghiên cứu autoscaling serverless theo chi phí và độ trễ, có mô phỏng và testbed Kubeless. Đây là tiền lệ Q1 sát bài toán. [Bài báo](https://doi.org/10.1016/j.future.2025.107873) |
| *Enhancing Machine Learning-Based Autoscaling for Cloud Resource Orchestration*, Journal of Grid Computing | Đã thử autoscaling học máy trên HUN-REN Cloud. Cùng tạp chí còn có một phương pháp chọn mô hình theo dấu hiệu tải và phát hiện bất thường. Đây là hai tiền lệ cho mục tiêu Q2. [Autoscaling trên HUN-REN](https://link.springer.com/article/10.1007/s10723-024-09783-1) · [Signature-based prediction](https://link.springer.com/article/10.1007/s10723-024-09764-4) |
| FeMux, EuroSys 2026 | Đối thủ gần nhất. Nhóm tác giả phối hợp nhiều bộ dự báo nhẹ, công bố trace sản xuất của IBM và triển khai trên Knative. Cần so chính sách trước cùng tín hiệu, thời điểm ra quyết định và ngân sách. [Bài và dữ liệu trong chú thích 1](https://cirrus.ece.ubc.ca/papers/eurosys26_femux.pdf) · [Mã tác giả](https://github.com/ubc-cirrus-lab/femux) |
| *Predictive Autoscaling with a Safety Net for Microservices*, 2026 | Đã thử kết hợp dự báo ngắn hạn với điều khiển phản ứng có rollback trên trace Alibaba. Một cơ chế chuyển giữa hai cách dự báo tự nó có độ mới thấp. [Bài báo](https://doi.org/10.1007/978-3-032-23304-2_22) |
| CEP và MemCast | Cả truy xuất chế độ cũ lẫn dùng kinh nghiệm dự báo đã có công trình trước. Điểm có thể đóng góp là định lượng giá trị tăng thêm của lịch sử từng đợt ngay sau tái kích hoạt, dưới ngân sách, đối chứng và chi phí triển khai cụ thể. [CEP](https://arxiv.org/abs/2506.14790) · [MemCast, ICML 2026](https://proceedings.mlr.press/v306/tao26a.html) |
| Khảo sát thực nghiệm trên tám trace FaaS, preprint tháng 11/2026 | Mô tả burst và khác biệt giữa nhà cung cấp đã có đối chứng rộng. Phân bố lịch sử trên một bản ghi riêng không đủ làm luận điểm chính. [Bản của tác giả](https://arxiv.org/abs/2611.05081) |

Quartile trong báo cáo là **SCImago SJR 2025, ngành Computer Networks and Communications**. Journal of Grid Computing thuộc Q2 và Future Generation Computer Systems thuộc Q1. Quartile xếp tạp chí theo ngành và năm. Nếu đơn vị xét hồ sơ theo JCR, cần tra lại đúng hệ đó. [SJR Journal of Grid Computing](https://www.scimagojr.com/journalsearch.php?q=800147111&tip=sid) · [SJR Future Generation Computer Systems](https://www.scimagojr.com/journalsearch.php?q=12264&tip=sid)

## Dữ liệu và mức độ phổ biến của sự kiện

Mình đã tải **169/169 CSV** của bản OpenDC v0.1 do Soufiane Jounaid chuyển từ Azure Functions 2019, kiểm MD5 theo Zenodo và ghi thêm SHA-256 cho từng tệp. Dữ liệu gồm **169 hàm × 10.080 phút liên tục**, tức **1.703.520 hàm-phút** trong một tuần. Đây là mẫu Azure đã được chọn và chuyển đổi cho mô phỏng. Giấy phép CC BY 4.0. Mẫu thăm dò 12 tệp đầu tiên theo thứ tự tên số chỉ có 1/122 đợt tiếp tục. Sau khi thấy kết quả đó, mình mở rộng ra toàn bản phát hành, giữ nguyên quy tắc 10 phút im lặng và 5 phút theo dõi. Toàn bộ bản OpenDC này được tính là dev đã xem. [Hồ sơ Zenodo và ghi công](https://zenodo.org/records/4044401) · [Bài gốc Azure](https://www.usenix.org/conference/atc20/presentation/shahrad)

| Đếm trực tiếp trên toàn bộ 169 hàm | Kết quả |
|---|---:|
| Hàm có ít nhất một mốc đủ điều kiện | 94/169 |
| Mốc có đủ 10 phút trước và 5 phút sau | 6.887 |
| Không có request nào trong 5 phút tiếp | 6.003 (87,16%) |
| Có ít nhất một request tiếp | 884 (12,84%), trải trên 42 hàm |
| Số request thực sự nằm trong các cửa sổ năm phút sau mốc, loại phút kích hoạt | 1.932 / 98.328 (1,96%) |
| Mốc đã có ít nhất một đợt cũ trong cùng tệp | 6.793 / 6.887 |

**Lịch sử đơn giản có giúp không?** Mình chạy ba đối chứng theo thứ tự thời gian. Với mỗi mốc, dự báo tổng số request trong năm phút tiếp theo. Quy tắc lịch sử lấy trung vị tối đa ba tổng đã quan sát xong của cùng hàm, dùng 0 nếu chưa có đợt trước. Toàn bộ mốc được chấm. Đơn vị là request trên mỗi cửa sổ, MAE thấp hơn tốt hơn. [Kết quả và định nghĩa](opendc-azure-baselines.json)

| Cách dự báo | MAE tính đều 6.887 mốc | MAE tính đều 94 hàm có mốc |
|---|---:|---:|
| Dự báo không có request tiếp | **0,2805** | 0,2137 |
| Lặp số request của phút kích hoạt cho mỗi phút trong năm phút kế | 8,6364 | 8,0917 |
| Trung vị ba đợt cũ cùng hàm | 0,3029 | **0,1997** |

Thứ hạng giữa lịch sử và dự báo 0 đổi theo cách tính trọng số. Ba hàm có nhiều đợt tiếp tục nhất đóng góp 375/884 đợt đó. Các số trên là mô tả trên dev, chưa có CI cho lợi ích của chính sách. Việc biết sau này hàm nào có burst chỉ được dùng để phân tích kết quả. Khi chạy thật, tiêu chí chọn hàm phải tính từ lịch sử có trước mốc. Tỷ lệ 1,96% giới hạn số request trực tiếp có thể hưởng lợi về độ trễ trong cửa sổ đã chọn trên mẫu này. Tiết kiệm do tránh cấp thừa ở những đợt tắt ngay là một giả thuyết riêng cần đo bằng replica-giây.

**Tệp bàn giao.** ZIP chứa các CSV nguyên byte từ Zenodo. Bảng TSV có một dòng cho mỗi sự kiện. Các cột bắt đầu bằng `label_` chỉ dùng để chấm. `idle_left_censored` cho biết khoảng im lặng đã bắt đầu từ trước hoặc ngay đầu bản ghi, nên số phút quan sát chỉ là cận dưới. [169 CSV gốc của bản chuyển đổi](opendc-azure-collection.zip) · [Bảng 6.887 sự kiện](opendc-azure-events.tsv) · [Manifest, nguồn và checksum](opendc-azure-collection.json)

**Dữ liệu cho lần đánh giá độc lập.** Huawei Public có 5.019 hàm trong 26 ngày, số request theo phút phù hợp để giữ nguyên định nghĩa sự kiện. Trace IBM trong FeMux có độ phân giải mili giây, thời lượng thực thi, ánh xạ pod cùng sự kiện scale, hữu ích để dựng replay có thời gian thực. Azure/OpenDC, Huawei và IBM có cách lấy mẫu và kiểu workload khác nhau. Cần phân tích tỷ lệ hàm đủ điều kiện và tải được bao phủ trên từng nguồn. Với IBM, tách nhóm có minimum scale bằng 0 và lớn hơn 0. [Joosen và cộng sự, SoCC 2023](https://arxiv.org/abs/2312.10127) · [Nasiri và cộng sự, EuroSys 2026](https://doi.org/10.1145/3767295.3769377)

## Thí nghiệm và tiêu chí quyết định

1. **Đánh giá độ phủ trên dev.** Ghi cả hàm chưa từng có mốc, sự kiện không có lần gọi kế tiếp, số lần lặp lại trên từng hàm và tỷ trọng request thuộc cửa sổ có thể can thiệp. Kiểm tra bao nhiêu request đến muộn đủ để replica mới có ích. Chỉ số tải theo phút phục vụ phép đo dự báo. Độ trễ từng request phải đến từ trace chi tiết hoặc load generator.
2. **Khóa so sánh dự báo.** Bao gồm dự báo 0, giữ nguyên tải phút đầu, seasonal hoặc EWMA, trung vị các đợt cũ, mô hình cây có cùng đặc trưng, bản bỏ ký ức và bản xáo lịch sử giữa các hàm tương đồng. Kiểm tra cả một hệ số trộn cố định. Chỉ dùng giá trị đích của đợt cũ khi cửa sổ năm phút đó đã trôi qua. Các hàm mới dùng fallback và vẫn được chấm.
3. **Khóa so sánh vận hành.** Đối chứng là Knative Pod Autoscaler và FeMux ở phần tác vụ hai bên cùng hỗ trợ. Chốt độ trễ cho phép của ứng dụng, thời gian khởi động, throughput của một replica và ngân sách trên calibration. Phát lại cùng chuỗi request, nhiều lần, đổi ngẫu nhiên thứ tự chính sách trên testbed và ghi tỷ lệ request vượt hạn, p95/p99, replica-giây, CPU/RAM của bộ điều khiển và độ trễ khi ra quyết định. Phân biệt số đo trên testbed và số mô phỏng từ trace. [Luồng request của Knative](https://knative.dev/docs/serving/request-flow/) · [Thiết lập RPS cho replica](https://knative.dev/docs/serving/autoscaling/rps-target/)
4. **Tách dữ liệu và ra quyết định.** Chia thời gian theo thứ tự, thêm nhóm hàm/ứng dụng chưa dùng để chỉnh phương pháp và một nhà cung cấp độc lập. Gộp bất định theo ứng dụng khi có ID, theo hàm khi chỉ có ID hàm. Phân tích cả toàn bộ request và riêng cửa sổ sau tái kích hoạt. Ví dụ ngưỡng đầu tư đề xuất là giảm tương đối ≥10% tỷ lệ request trễ hạn ở cùng ngân sách replica-giây, CI ghép cặp 95% loại 0, báo cả mức giảm tuyệt đối và mẫu số. Chốt ngưỡng với yêu cầu vận hành trước lần test. Nếu tỷ lệ nền gần 0, không thể kiểm tra hiệu ứng tương đối một cách có ý nghĩa. Nếu không có đủ đợt lặp hoặc lịch sử xáo cũng đạt kết quả tương đương, dừng việc mở rộng mô hình.

## Compute, ngân sách và thời gian

| Giai đoạn | Nguồn lực và điều kiện đầu tư |
|---|---|
| Những gì đã đo được | RTX 4050 Laptop 6 GB, RAM khoảng 16 GB. Mười hai vòng huấn luyện student mất tổng 76,8 giây. Cache teacher dev và train mất 15,4 giây ngoài phần nạp model. Ở phép profile khác, Chronos-2 chạy 1.280 mốc × hai context trong 11,17 giây sau warm-up. Không lấy các con số này làm thời gian đầu cuối của nghiên cứu mới. [Báo cáo pilot](../../results/pilot-v1/PILOT_REPORT.md) · [Phép đo phần cứng](../PILOT_GPU.md) |
| Pilot trên máy hiện có | Dự toán 3–5 ngày làm việc để chuẩn hóa thời gian, đo độ phủ, viết đối chứng và phát lại dữ liệu. Dành 4–12 giờ chạy trên máy CPU cho một vài cấu hình. Mô hình cây và quy tắc lịch sử cần 0 giờ GPU. Nếu cần đối chứng GRU/Chronos-2, đặt trần ban đầu 2–6 giờ GPU trên 4050, đo throughput 1.000 mốc rồi mới nhân rộng. Tiền thuê cho pilot có thể bằng 0, chưa tính điện và công. |
| Kiểm chứng hệ thống | Dự toán thêm 2–4 tuần công cho tích hợp Knative, hiệu chỉnh công suất, chạy lặp và kiểm tra một nhà cung cấp khác. Kịch bản chi phí là ba VM CPU chạy 24–72 giờ, bằng 72–216 VM-giờ. Với VM CPU riêng 2 vCPU/8 GiB giá 0,09375 USD/giờ, phần compute khoảng 6,75–20,25 USD, chưa tính lưu trữ rời, lưu lượng vượt gói, thuế, lần chạy lại hay công kỹ sư. Giá áp dụng cho cấu hình minh họa. [Bảng giá DigitalOcean](https://www.digitalocean.com/pricing/droplets) |
| Dung lượng | Bản OpenDC phát hành có khoảng 164 MB CSV chưa nén. Với IBM nên chọn nhóm ứng dụng và khoảng thời gian theo quy tắc đã khóa trước, xử lý theo phân vùng và đo dung lượng thực tế trước khi tải toàn bộ. [OpenDC](https://zenodo.org/records/4044401) · [Bài mô tả trace IBM](https://doi.org/10.1145/3767295.3769377) |

**Giá trị ứng dụng hiện tại còn hẹp.** Mốc này chỉ bao phủ 1,96% số request ở bản OpenDC. Lợi ích kinh tế chỉ đáng theo tiếp nếu tìm được tải chịu phạt độ trễ cao hoặc nhiều lần cấp dư có thể tránh, và hiệu ứng lặp lại ngoài Azure. Nhóm SRE có thể thử chính sách khi chi phí giữ replica nhàn rỗi đáng kể, thời gian khởi động đủ dài để ảnh hưởng các request sau, và một hàm có nhiều đợt hoạt động tương tự nhau. Giá trị giảm mạnh ở hàm chỉ phát một request mỗi đợt, ở dịch vụ đã có dư công suất, hoặc khi bộ scale phản ứng bắt kịp trước lúc chính sách mới có thể can thiệp. Ưu tiên đầu tư một tuần người làm cho dữ liệu và baseline. Chỉ cấp ngân sách testbed sau khi kiểm được độ phủ và giá trị dự báo ngoài mẫu.

Crawl4AI đã đọc các nguồn USENIX và Knative. Agent Reach đã đọc bài Springer về rollback một phút. Kênh GitHub của Agent Reach bị giới hạn tần suất ở lần tra kho Azure. Dữ liệu thăm dò tải trực tiếp từ Zenodo. Bài báo và hạng tạp chí được đối chiếu với trang tác giả, nhà xuất bản, Crossref và SCImago.
