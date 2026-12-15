# Quyết định B2 ngày 02/12/2026

**Dừng đầu tư vào các policy đã thử ở B2. Giữ FeMux làm mốc. Chưa có căn cứ thuê máy Linux, cụm Knative hoặc GPU cho B3–B5.** Trong cả bốn cấu hình, điểm ước lượng của đối chứng rẻ tốt nhất đều kém bản FeMux dùng bộ chọn chỉ học trên train. Cây thăm dò cũng kém trên từng ngày dev. Cổng cấp CPU cho ứng viên yêu cầu giảm ít nhất 10% RUM; cổng thử encoder yêu cầu ít nhất một tín hiệu nhân quả cải thiện nhất quán ở hai ngày. Cả hai điều kiện đều chưa đạt. Ngưỡng tăng thêm 2% chỉ áp dụng sau một lượt thử encoder đủ điều kiện. [Thiết kế đã đăng ký](protocol.md) · [Bảng B2, từng ngày và hai ngày gộp](headroom.tsv)

## Chi phí thực đo trong replay

Mỗi policy nhận cùng 18.981 request của 12 owner trên 24 app-ngày, gồm cả các phút yên lặng. Ở cấu hình chính, thời điểm đến được rải đều trong phút, thời gian startup là 808 ms. Vòng replay hoàn tất toàn bộ request và tính cả chi phí sau cửa sổ. Các giá trị dưới đây là điểm mô phỏng có điều kiện theo trace.

| Policy trong cùng replay | Cold start | GB-giây lãng phí | RUM | Mức giảm RUM so với FeMux |
|---|---:|---:|---:|---:|
| FeMux, bản port 5 forecaster, chọn cụm trên train | 837 | 94.873,10 | 1.627,98 | mốc |
| Phân vị, 60 phút lịch sử | 138 | 175.290,33 | 1.869,86 | −14,86% |
| Cây hồi quy chi phí hành động | 3.410 | 150.945,63 | 4.269,43 | −162,25% |

Đối chứng phân vị tiết kiệm 699 cold start, tương đương 564,79 RUM, và dùng thêm 80.417,23 GB-giây, tương đương 806,67 RUM. Kết quả ròng là **tốn thêm 241,88 RUM**. Riêng ngày 11 nó tốn thêm 17,67%, ngày 12 thêm 12,08%. CI bootstrap ghép cặp 95% cho **mức giảm** của hai ngày là [−65,46%; +16,49%], với bốn owner trong mỗi tầng tải. CI rộng hơn mục tiêu độ chính xác 5 điểm phần trăm. Cổng đầu tư dùng điểm dev và dấu qua các cấu hình; CI này vẫn cho phép một mức giảm dương ở quần thể rộng hơn. [Điểm, thành phần và CI của từng policy](replay/runs/b2-cpu-001/policy-summary.tsv)

Đối chứng dùng kịch bản lấy 1 hoặc 3 đoạn tải tiếp diễn từ train, chọn k = 3 trên calibration. Tại mỗi tick nó định giá lại bốn hành động trong trạng thái pod hiện tại qua 15 phút và xả hàng đợi. Nó ước lượng phần service/startup còn lại từ quan sát quá khứ. Bản dùng lịch sử gần đạt RUM 5.181,65; thêm lịch sử ngày trước cho 6.223,02. Phép so bổ sung này được ghi thiết kế sau khi phát hiện đối chứng lookup ban đầu chỉ lấy chi phí đã lưu trên train. Cả hai cách đều có hàng riêng trong bảng chấm. Kiểm độc lập tái tạo đủ 672 quỹ đạo lõi và 192 quỹ đạo planner từ tape đã lưu. [Planner và giới hạn](replay/scenario/REPORT.md) · [Biên nhận lõi](replay/runs/b2-cpu-001/audit.json) · [Biên nhận planner](replay/scenario/planner-001/verification.json)

## Dư địa và độ nhạy

| Lịch đến | Startup | RUM FeMux | RUM phân vị | Mức giảm của phân vị | Dư địa khi biết trước tương lai |
|---|---:|---:|---:|---:|---:|
| Rải đều | 808 ms | 1.627,98 | 1.869,86 | −14,86% | 49,99–54,03% |
| Rải đều | 5.000 ms | 1.765,99 | 1.877,68 | −6,32% | 49,62–69,61% |
| Dồn giữa phút | 808 ms | 8.692,21 | 8.955,61 | −3,03% | 82,65% |
| Dồn giữa phút | 5.000 ms | 8.692,21 | 8.955,61 | −3,03% | 82,65% |

Ở cấu hình chính, chi phí tối ưu của toàn mẫu nằm trong **[748,38; 814,21] RUM**. Cận dùng đủ 33 hành động, từ 0 đến 32 replica. Khi mọi hành động kết thúc phút với pod sẵn sàng hoặc đã thu hồi, và startup chủ động xong trước request đầu tiên, pod nhàn được giữ lại và pod mới khởi tạo chịu cùng đơn giá bộ nhớ trong khoảng đợi. Với cùng mục tiêu, trạng thái và chi phí hội tụ trước request đầu tiên. Do đó có thể lấy min theo phút đến biên đầu tiên chưa chứng minh được điều kiện tách. Đoạn sau dùng cận bảo thủ cùng chi phí của một đường khả thi; không cộng các min cục bộ có trạng thái đầu tùy ý. Có nghiệm chính xác cho 20/24 app-ngày ở cấu hình chính, 24/24 ở hai cấu hình dồn cụm. Vét cạn đường hành động trên ca ngắn và phát lại liên tục các prefix chứng nhận đều khớp. [Cận từng app](replay/runs/b2-cpu-001/paired-bounds.tsv) · [Dữ liệu chứng nhận](replay/runs/b2-prefix-001/bounds.tsv)

Ở lịch dồn cụm, các lần đến nằm giữa phút và startup hoàn tất đủ sớm cho những ca trong mẫu. Cách tính chi phí gồm cả thời gian startup và nhàn rỗi cùng mức GB-giây có thể cho cùng RUM ở hai startup. D02 cho thấy hậu quả thực tế của giả định về lịch đến. Với 45.366 invocation có timestamp chi tiết hơn, thứ hạng giữa target 0 và quy tắc dùng độ bận phút trước đảo ở 6/24 phép so khi gộp rồi dựng lại lịch. Đây là phép nhạy trên ba quy tắc chẩn đoán. Việc hạng đổi ở D02 chưa cho biết hiệu ứng của ứng viên trên Knative. [Đối chiếu lịch trên Azure 2021](d02/REPORT.md)

## Độ phủ và giới hạn kết luận

12 app dev là mẫu có chủ đích theo ba tầng tải ngày đầu trong tổng số 3.893 app thuộc nhóm dev. Hai ngày có 316.313.842 request được ghi ở toàn nhóm; mẫu chiếm khoảng **0,0060%**. Tỷ trọng RUM toàn nhóm chưa biết vì chi phí FeMux mới được chạy trên mẫu. Do đó cả cận 49,99–54,03% và CI của ứng viên chỉ áp dụng cho pilot. FeMux ở B2 dùng 10 cụm fit trên 57 block train của ba app, ngưỡng và giới hạn chung của replay. Figure 11 phải chỉ tái chạy phân vùng hai app. Chưa có phép thử chứng minh vượt benchmark công bố. [Mẫu số dev](b0/dev-denominators.tsv) · [Bảng Fig. 11](baseline-reproduction.tsv)

Quy tắc phân vị có RUM thấp hơn ở 4/12 app. Bỏ app đóng góp nhiều RUM FeMux nhất làm mức tăng chi phí của phân vị lên 26,16%. Ở các phút có request trở lại sau ít nhất mười phút im lặng, phân vị tốn 78,8 RUM và FeMux 111,6; ở các phút còn lại lần lượt là 1.791,0 và 1.516,4. Đây là quy chi phí theo phút đã xảy ra. Hai ca tải tổng hợp lặp đều và đổi pha 30 phút đều cho cùng chi phí giữa hai lookup gần/xa. Hai control đó không phân biệt được giá trị của lịch sử xa ở các policy đã fit. [Lát cắt chính sách](replay/runs/b2-cpu-001/subgroups.tsv) · [Hai control cơ chế](replay/runs/b2-cpu-001/history-controls.tsv)

## Cấu hình và quyết định thuê máy

Máy Windows 11 dùng Ryzen 5 7535HS, 6 lõi/12 luồng, 15,19 GiB RAM khả dụng theo hệ điều hành. Không sử dụng GPU. Chấm archive mất 12,96 giây; phần chạy dev của Figure 11 sau khi khôi phục mất 176,36 giây và đạt đỉnh 389.529.600 byte RAM cho tiến trình. Thời gian run đầu bị gián đoạn chưa đo trọn. B2 sinh 1.333 snapshot × 4 hành động × 15 phút, mất 2,48 giây sau nạp dữ liệu. Chuẩn bị hành động của FeMux cùng phép kiểm đổi suffix mất 658,19 giây; peak working set quan sát được ít nhất 278 MiB. Hai lượt chấm lõi mất 3,77 và 17,07 giây sau nạp. Planner chạy calibration 1,78 giây và dev 18,27 giây; đỉnh dev 192.307.200 byte. D02 xử lý luồng 305 MB đã giải nén qua pipe, đỉnh riêng của tiến trình giải nén quan sát được 560,6 MB. Các peak trên đo ở từng tiến trình. [Hồ sơ FeMux](femux/README.md) · [Tài nguyên B2](replay/runs/b2-cpu-001/cpu-resources.json) · [D02](d02/d02-sensitivity-001/receipt.json)

Thư mục nghiên cứu và cache nguồn riêng cộng lại khoảng **1,29 GB** theo kích thước tệp logic. Ổ D: còn khoảng **18,2 GB** khi kiểm. Với đúng hỗn hợp pilot, một triệu rollout có chi phí ngoại suy khoảng 0,13 giờ CPU lõi đơn cho bước sinh nhãn; không bao gồm tạo forecast, I/O, tăng tải hay thử mô hình khác. Chỉ để định cỡ một lần tái lập rộng hơn, hai app nhỏ đã đo gợi ý 477–664 giờ một worker cho 23.690 app nhỏ theo cấu hình rút gọn. Thời gian và RAM cho app lớn, đủ tám forecaster và triển khai Knative vẫn chưa đo. Hồ sơ hiện tại ủng hộ **kết thúc tại B2**. B3–B5, mở tập xác nhận, GPU và cụm live chỉ trở lại phạm vi khi chủ dự án chọn một nghiên cứu tiếp theo. [Sổ chạy và hash](runs.tsv)

## Hồ sơ giao

Nhánh A đã khép ở trạng thái chưa chấm vì thiếu cam kết chung của ba scope. B0 có manifest, phần loại trừ do đã xem, sổ truy cập, đối thủ và thiết kế đánh giá. Đã chấm lại tám điểm của archive Fig. 11 trái, tái sinh một phân vùng Fig. 11 phải, và kiểm hành động khi bộ chọn đổi giữa hai forecaster. Phần khôi phục, sai lệch cửa sổ, sai khác với số tác giả và giới hạn của bộ chấm đều có trong hồ sơ. Hai AI reviewer ở các phiên riêng đã kiểm mã, số liệu và các trường hợp rò rỉ thời gian. [PDF chẩn đoán A](forecasting/diagnostic.pdf) · [Hồ sơ A](forecasting-closure.md) · [Nguồn và lineage B0](b0/data-sources.md) · [Đối thủ](b0/prior-art.tsv) · [Phép kiểm đổi forecaster](replay/runs/b2-cpu-001/switch-control-nonconstant.json)
