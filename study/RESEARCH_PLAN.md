# SelectiveStream · Kế hoạch từ pilot đến bài báo

**Kết quả thực hiện ngày 01/12/2026.** Pilot đã đi đến quyết định dừng mở rộng gate hiện tại theo ngưỡng khóa trước calibration. Toàn bộ số đo, điều kiện áp dụng và lệnh tái lập nằm trong [báo cáo thực nghiệm](../results/pilot-v1/PILOT_REPORT.md) và [hướng dẫn chạy pipeline](PILOT_RUNBOOK.md). Phần dưới đây ghi lại kế hoạch ban đầu.

Bản kế hoạch ngày 01/12/2026. Mục tiêu của tác giả là phát triển một mô hình dự báo mới. Quyết định trước mắt là **chạy một pilot trọn vòng trên RTX 4050, dùng dữ liệu phát triển để quyết định có đầu tư vào nghiên cứu chính hay không**. Hiệu quả của selective gate vẫn là giả thuyết. [Kế hoạch pilot chi tiết](PILOT_PLAN.md)

## 1. Bài toán và phần dự kiến đóng góp

Hai máy có tải đỉnh khác nhau khi hoạt động bình thường (A), rồi cùng đi qua đợt bảo trì có tín hiệu tải giống hệt nhau (B). Khi nhận thông báo bảo trì đã kết thúc, mô hình phải dự báo tải trước khi nhìn thấy giá trị mới. Trong B, dùng lại đỉnh tải A có thể làm dự báo kém đi. Khi A quay lại, thông tin đó có thể quyết định dự báo đúng. Ở bước sau, cho mỗi máy nhiều chế độ cũ để đo khả năng chọn đúng ký ức.

Student là một GRU có trạng thái nhanh và chậm, số byte bộ nhớ trên mỗi luồng cố định. Gate đọc quyết định ký ức chậm ảnh hưởng bao nhiêu đến dự báo. Khi train, Chronos‑2 đóng băng dự báo hai lần ở cùng thời điểm. Lấy sai số với lịch sử gần trừ sai số với lịch sử dài làm tín hiệu thực nghiệm về giá trị của lịch sử. Tương lai chỉ dùng để chấm offline. Khi triển khai, student tự cập nhật state, giữ nguyên trọng số. Câu hỏi kiểm chứng là tín hiệu này có giúp student dự báo tốt hơn ngay khi chế độ cũ quay lại so với cùng kiến trúc học chưng cất thông thường (KD) hay không. [Hợp đồng nghiên cứu](NEW_STUDY.md)

| Nghiên cứu kế thừa | Phần dùng trong bài |
|---|---|
| *The Unused Input* (P06) | Kế thừa phép can thiệp vào state. Mở rộng từ nạp thông tin ban đầu sang đo việc giữ và đọc lại thông tin sau một đoạn nhiễu. |
| CEP, FSNet, *Breaking Context Inertia* | Dùng truy xuất forecaster cũ, bộ nhớ liên tưởng và reset cửa sổ làm đối chứng cho tình huống chuyển chế độ. |
| DistilTS, TiRex‑2, GIFT-Eval | Kế thừa KD và chuẩn so chất lượng dự báo/chi phí. Với TiRex‑2 phải ghi rõ dùng giao diện nào trước khi so latency streaming. |
| Claude Fable, GPT Astra, Gemini Carbon | Có thể giúp lập trình, rà phương pháp và viết bài. Nếu dùng một hệ đọc toàn lịch sử làm đối chứng, ghi riêng điều kiện quan sát và chi phí. Khả năng của agent nghiên cứu và khả năng dự báo của student là hai phép đo khác nhau. |

Phần có thể đóng góp là bằng chứng về **giám sát gate đọc dưới cùng ngân sách bộ nhớ**, thể hiện ở cả sai số lẫn tác động của việc hoán đổi state. Tính mới tuyệt đối chưa được xác lập. [Đối chiếu paper và giao thức](EVALUATION.md)

## 2. Điểm xuất phát đã kiểm chứng

| Có sẵn | Ý nghĩa đối với quyết định |
|---|---|
| Họ tổng hợp một chế độ, 160 cặp train/dev, 48 calibration, 96 golden | ABA và ABC dùng chung một dự báo khi prefix và tín hiệu giống nhau. Có thêm đích sau ba quan sát mới để phân biệt nhớ ngay với học lại nhanh. |
| ETTh1/ETTh2, Bitbrains fastStorage/H của 1.250 VM, RobotShop Application | ETT và Bitbrains dùng cho benchmark công khai. RobotShop giữ riêng 91 đoạn từ một hệ thống để đánh giá dự báo số cuộc gọi. Dữ liệu này không xác nhận nhãn drift trong tự nhiên. |
| Máy chấm, manifests kèm hash, code CEP/FSNet và kết quả tác giả | Đợt chuẩn bị đã kiểm 63 mục snapshot và 5 test. Trên Bitbrains, MASE Naive 1,40785642 và Seasonal Naive 1,29851246 được tái lập trong sai lệch dưới 4 × 10⁻⁹. [Biên nhận](../results/preparation/gift_replay.json) |
| Ryzen 5 7535HS, RAM khoảng 16 GB, RTX 4050 Laptop 6 GB, môi trường riêng đã cài CUDA | Chronos‑2 FP32 chạy 1.280 origin × 2 context trong 11,17 giây sau warm-up; mức toàn GPU cao nhất lấy mẫu được là 1,27 GiB. GRU đơn hidden 64 train 320 mẫu, trung vị 0,118 giây/epoch. Phải đo lại với student hai state và workload chính. [Cấu hình, checkpoint và lệnh chạy](PILOT_GPU.md) |

**Kết quả làm thay đổi thiết kế pilot.** Trên dev, MAE ở bước đầu A quay lại là 4,993 cho last value, 4,889 cho Chronos‑2 đọc toàn lịch sử và 0,142 cho quy tắc lưu một số biết chu kỳ. Một phép tính thăm dò dùng bình phương tối thiểu đã đạt khoảng 0,124, chưa được đóng gói vào baseline. Chronos‑2 xếp đúng thứ tự cao/thấp ở 125/160 cặp, nhưng khoảng cách dự báo trung bình chỉ 0,045 trong khi khoảng cách thật là 5,135. Sau ba quan sát A mới, MAE lịch sử dài xuống 0,373. Vì vậy ưu tiên kiểm tra xem teacher có dạy được *chọn đúng và khôi phục đúng độ lớn* trước khi tăng quy mô. [Dự báo teacher](../results/hardware/20261201T102135Z/report.json) · [Phân tích ghép cặp](../results/hardware/20261201T102135Z/paired_dev_diagnostic.json) · [Quy tắc một số](../results/preparation/one_number.json)

## 3. Lịch pilot đề xuất

Ước lượng dưới đây tính theo ngày làm việc gồm triển khai và kiểm tra. Chi phí thuê dự kiến bằng 0. Bước sau phụ thuộc bằng chứng của bước trước.

| Mốc | Công việc | Đầu ra và điều kiện chuyển bước |
|---|---|---|
| Ngày 1 · Đối chứng và dữ liệu | Đưa quy tắc ước lượng biên độ vào pipeline. Tạo họ dev có hai chế độ cũ, xáo thứ tự, có cả đỉnh trên/dưới mức B. Tín hiệu cho biết chế độ nào quay lại và không tiết lộ biên độ. Ghép các stream cùng B và cùng cue. | Dataset card, seed, split theo cặp, bài test chống rò rỉ. Bảng tra hai biên độ phải gọi lại đúng đích. Đăng ký một tập calibration riêng cho họ mới trước khi xem kết quả. |
| Ngày 2 · Kiểm tra teacher | Cache Chronos‑2 dài/ngắn tại cùng origin, cùng cue; context dài phải thấy được các chế độ cũ. Đo sai số đầu lần quay lại, khoảng cách giữa hai stream và tác dụng trong B/C. | CSV ghép cặp. So utility thật với xáo trong cùng nhóm điều kiện. Nếu chỉ thấy dịch toàn bộ dự báo lên hoặc xuống, ghi lại và sửa tín hiệu trên dev trước khi train diện rộng. |
| Ngày 3–4 · Student và can thiệp | Cùng dual-state GRU, so direct training, ordinary KD, KD + utility thật và KD + utility xáo. Cùng byte state, số tham số, dữ liệu và ngân sách tune. Chạy seed 101 để kiểm đường chạy từng bước. Đổi riêng slow state giữa hai máy, giữ fast state và cue; chạy lặp giữa B. | Lưu checkpoint, forecast CSV, byte state, thời gian và hướng/độ lớn dự báo thay đổi sau swap. Thử một split phát triển của ETT để phát hiện lỗi giao diện trên chuỗi thật. |
| Ngày 5–7 · Quyết định | Sau dev, ghi bằng số mức giảm MAE tối thiểu có giá trị và mức tăng lỗi B/C chấp nhận được, trước khi đọc calibration. Cố định công thức loss và cấu hình. Chạy ba seed 101/202/303, gồm lần train lại seed 101 nếu cấu hình thử trước có thay đổi. | Một báo cáo pilot có sai số theo seed, hiệu MAE theo cặp, CI và chi phí. Replay từ CSV trong môi trường sạch. Tác giả và agent chọn đi tiếp, sửa giả thuyết, hoặc dừng hướng gate. |

**Phép so chính** là MAE của dự báo đầu tiên khi chế độ cũ quay lại, lấy gate thật trừ ordinary KD. Lấy trung bình hiệu qua seed bên trong từng cặp, sau đó bootstrap cặp để tính CI 95%. Tách riêng lỗi trong B, lỗi sau ba bước C, độ lớn hiệu ứng swap và byte trạng thái. Khi hai tương lai chưa thể phân biệt từ đầu vào, cả hai phải nhận cùng dự báo. Với phép so nhiều chỉ số phụ, đăng ký trước cách điều chỉnh hoặc ghi rõ tính thăm dò.

**Quy tắc quyết định.** Đi tiếp khi hiệu quả có ý nghĩa thực tế trên calibration, nhất quán qua seed, suy giảm khi xáo utility, swap kéo dự báo về ký ức của luồng cho, và lỗi trong B/C nằm trong giới hạn. Nếu bảng tra đạt ngang gate, chỉ mở rộng khi có một lợi ích khác có thể đo trong tình huống thực tế đã xác định. Nếu teacher yếu, sửa giám sát và thử trên dev mới. Nếu CI rộng, dùng phương sai pilot để tính số cặp cho lần xác nhận. Nếu quy tắc đơn giản giải quyết bài và gate không có lợi ích, dừng đầu tư vào kiến trúc này. Công bố một bài chẩn đoán thay thế là quyết định riêng của tác giả.

## 4. Đường đến bài báo nếu pilot đạt

1. **Tái lập đối thủ công khai.** Bắt đầu ETTh1, target LULL, horizon 30. MSE công bố của TimeMixer/TimeMixer+CEP là 0,295/0,274; horizon 60 là 0,376/0,371. Dùng đúng split, scaler và delayed feedback của tác giả, lưu độ lệch tái lập. Trên Bitbrains H/short, các điểm neural công bố là Chronos‑2 0,931 và TiRex‑2-Zeroshot 1,067 MASE. Các điểm neural trên hai giao thức này còn chờ chạy lại. Đối chiếu từng model trên cùng metric, cùng horizon và điều kiện quan sát. Báo riêng chi phí pool/replay, state, p95 latency và phần cứng. [Bảng tham chiếu](../references/published_benchmarks.tsv)
2. **Khóa nghiên cứu chính.** Dựa vào pilot để chốt cỡ mẫu, metric, ngân sách, checkpoint, preprocessing, seeds, cách loại mẫu, mã scorer và thứ tự so sánh. Nếu luận điểm chính là chọn giữa hai ký ức, cần một bộ giữ lại độc lập cho *họ hai chế độ*, với generator/seed đã khóa và chưa dùng để sửa phương pháp. Bộ 96 cặp hiện có chỉ xác nhận họ một chế độ. Khóa split theo thực thể/nguồn, kiểm tra exposure pretraining và nhờ phản biện phương pháp độc lập đọc bản đã ghim hash.
3. **Đánh giá golden.** Job dự báo chỉ thấy prefix và checkpoint, job chấm riêng giữ đáp án. Lưu forecast và biên nhận bất biến cho từng phương pháp/seed. Bộ tổng hợp kiểm chứng cơ chế. RobotShop kiểm tra khả năng dự báo KPI trên một deployment. Muốn kết luận rộng sang hệ thống mới cần bổ sung nguồn real held-out độc lập. Nếu dùng gold để sửa mô hình, chuyển nó sang lịch sử phát triển và dùng tập khác cho xác nhận.
4. **Viết và tái lập.** Sinh bảng từ kết quả đã khóa; báo đủ kết quả âm, seed và bất định, phân biệt số của paper gốc với số tự đo. Người thứ hai chạy lại scorer từ predictions và kiểm hash; đóng gói recipe, model card, manifest, license và giới hạn. Tác giả quyết định venue, duyệt nội dung và việc công bố. [Giao thức đầy đủ](EVALUATION.md)

## 5. Ngân sách và phân công

Agent phụ trách code, run, log thí nghiệm, benchmark, kiểm nguồn và bản thảo. Tác giả quyết định thay đổi mục tiêu, mở rộng chi phí, mở gold và công bố. Có thể cấp quyền làm việc đầy đủ trong repo trong giai đoạn dev, rồi tách quyền truy cập của runner khỏi đáp án ở giai đoạn xác nhận.

Dùng RTX 4050 cho toàn pilot. Sau khi có student thực, đo một run ở context, batch và bộ dữ liệu đích, rồi nhân với số cấu hình × seed và cộng thời gian tạo cache, chạy đối chứng, tái lập. Cân nhắc Colab cho job ngắn có resume; thuê GPU riêng theo giờ nếu cần cấu hình cố định hoặc tổng thời gian vượt khả năng dành máy. Các mốc 50 CU cho pilot và 600 CU cho dự án trong dossier là trần dự toán lịch sử; chưa có cam kết chi tiêu. Chưa có hạn nộp hoặc venue đã chốt.

**Việc đầu tiên sau khi duyệt kế hoạch:** đưa baseline ước lượng biên độ vào máy chấm và thử bảng tra hai ký ức trên dev. Kết quả của bước này quyết định có đáng dùng teacher để huấn luyện gate hay không.
