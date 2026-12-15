# Phản biện độc lập trước khi nộp TMLR · v5

**Risk-constrained first-return recall in streaming forecasting**  
Bản đọc là [PDF 20 trang](first-return-v5/paper/manuscript.pdf) và [supplement](selectivestream-first-return-v5-tmlr.zip). Đây là báo cáo nội bộ, không nằm trong gói nộp.

## Phán quyết nếu giữ nguyên bản này

**Leaning reject.** Tôi sẽ xem lại để chuyển sang leaning accept nếu tác giả khắc phục các điểm chặn bên dưới. Tôi rút lại khuyến nghị nộp ngay ở vòng kiểm tra trước. Khi đó phần kiểm tra chéo chỉ bao phủ abstract, Bảng 1 và mục 4.1. Lần đọc toàn văn phát hiện vấn đề ở diễn giải thí nghiệm phụ, phạm vi của kết luận và một công thức.

- **Bằng chứng chính xác, rõ và thuyết phục cho toàn bài? Chưa.** Tôi tin kết quả so sánh chính trong phạm vi hẹp đã kiểm tra. Tôi chưa chấp nhận ngôn ngữ nhân quả ở C.1, diễn giải hiệu quả sau chuyển trạng thái ở C.3–C.4 và mô tả thống nhất cho các giao thức thực tế khác nhau.
- **Có độc giả TMLR quan tâm? Có.** Đánh giá cùng dự báo trên hai tương lai có thể tách giá trị của ký ức khỏi chi phí khi cue mất hiệu lực. Câu hỏi thiết thực hơn nữa là cần lưu bao nhiêu thông tin ngoài dấu và ai chịu chi phí khi tái phân bổ ngân sách.
- **Broader impact.** Không thấy vấn đề đạo đức đặc thù đòi hỏi một thí nghiệm trên người. Rủi ro chính khi ứng dụng là đọc giới hạn trung bình như bảo đảm cho từng dịch vụ. Cần nêu rõ trước mọi khuyến nghị triển khai.

Áp dụng [mẫu reviewer](https://jmlr.org/tmlr/reviewer-guide.html) và [tiêu chí chấp nhận](https://jmlr.org/tmlr/acceptance-criteria.html). TMLR cho phép thu hẹp kết luận khi bằng chứng còn thiếu. Thiếu SOTA, thiếu một bộ dữ liệu thực hay định lý ngắn tự chúng không quyết định reject. [Chính sách về công cụ AI](https://jmlr.org/tmlr/editorial-policies.html) đặt trách nhiệm kiểm chứng lên tác giả. Trang 8 đã khai báo AI hỗ trợ. Tác giả cần tự kiểm tra và chịu trách nhiệm cho nội dung, đặc biệt các chứng minh và tuyên bố về lịch sử thí nghiệm.

## 1. Điều tôi tin sau khi kiểm tra

Bài có hai lớp kết quả cần đọc riêng. Mục 3 giải bài toán oracle. Mục 4.1 so sánh hai quy tắc triển khai cụ thể. Cả hai được hỗ trợ trong những giả thiết đã nêu.

| Phép kiểm tra | Lần đầu | Replication |
|---|---:|---:|
| Cặp độc lập | 16.384 | 65.536 |
| MAE ABA của clipping trừ sign | −0,339923 | −0,340253 |
| MAE ABC của clipping trừ sign | −0,001645 | +0,001265 |
| Sai số chuẩn ABC | 0,002237 | 0,001118 |
| CI 90% ABC | −0,005325 đến +0,002034 | −0,000573 đến +0,003103 |
| TOST p | 0,066854 | 0,000416 |
| Quyết định đồng thời | Trượt | Đạt |

Tôi tính lại chênh lệch và TOST từ CSV ghép theo regime, pair_id, member. Lấy trung bình hai thành viên trước khi tính phương sai từng nhóm, gán trọng số 1/2 cho mỗi nhóm. Kết quả khớp [lần đầu](first-return-v5/results/clipping-v1/metrics.json) và [replication](first-return-v5/results/clipping-replication/metrics.json). Cận trên 95% ABA của replication là −0,339428. Hai cận trên của ABC harm là 0,035562 và 0,038096. Khoảng 90% nằm cách biên gần nhất khoảng 0,001897. Khoảng 95% ABC vẫn chứa 0. Kết quả hỗ trợ tương đương theo dung sai, không xác nhận clipping có ABC nhỏ hơn. Xem [Lakens về TOST](https://doi.org/10.1177/1948550617697177).

Replication được quyết định sau khi xem lần đầu, cố định mẫu mới, không gộp mẫu, cùng policy và cùng simulator. Đây là độc lập về các cặp lấy mẫu. Cả hai lần dùng chung thiết kế, mã nguồn và calibration. Không nên mô tả như tái lập bởi nhóm ngoài hoặc hai lần thành công. Nếu lo ngại chọn lần thuận lợi, ngay cả lấy 2 × 0,000416 ≈ 0,000833 cho riêng TOST qua hai lần cũng vẫn nhỏ. Đây chỉ là kiểm tra độ nhạy, không thay thế kế hoạch gốc hoặc điều chỉnh cho mọi thử nghiệm trước. Chứng từ hash cục bộ kiểm được tính nhất quán. Chúng không chứng minh độc lập thời điểm đăng ký công khai hoặc việc chưa ai từng xem kết quả. Nên dùng “locally frozen before outcome generation” và nêu ngày trình tự nếu không có đăng ký bên ngoài.

## 2. Ba phản biện có thể thay đổi quyết định

### A. Hiệu quả lớn đến từ một bit thông tin hay từ clipping liên tục?

**Trang 2–5, mục 3 và 4.1.** Lịch sử có đúng bốn chu kỳ, trung tâm 8 đã biết. Trong cả hai regime, 2z có kỳ vọng bằng biên độ có dấu và độ lệch chuẩn xấp xỉ 2 × 0,15 / √48 = 0,0433 trước làm tròn. Khoảng cách hai độ lớn là 1,9, xấp xỉ 44 lần độ lệch chuẩn này. Phase jitter tạo lịch sử khác nhưng giữ nguyên trung bình tín hiệu cho hai policy chính. Hai regime không cung cấp hai thử thách nhận dạng độc lập cho chúng.

**Đối chứng hậu nghiệm.** Dùng cùng anchor và dấu. Thêm một bit cho biết 2|z| ≥ 0,5. Khi nhỏ dịch 0,1, khi lớn dịch √0,83 ≈ 0,91104. Hai mức được suy ra từ hỗn hợp lý tưởng đã biết vì (0,1² + 0,83)/24 = 0,035. Đây là baseline biết phân phối, không được hiệu chỉnh lại trên calibration gốc. Trên dự báo đã lưu, bit này được khôi phục chính xác bằng |clipping − anchor| ≥ 0,5 vì cap > 0,5. Chênh lệch giữa nhóm rất rõ, giá trị lớn nhất dưới ngưỡng ở replication là 0,27321 và nhỏ nhất ở nhóm trên là 0,91533.

| Mẫu | Quy tắc | ABA MAE | ABC harm |
|---|---|---:|---:|
| Gốc | Clipping | 0,609563 | 0,034098 |
| Gốc | Hai mức | 0,610012 | 0,033568 |
| Replication | Sign | 0,950439 | 0,034533 |
| Replication | Clipping | 0,610186 | 0,035798 |
| Replication | Hai mức | 0,610653 | 0,035382 |

Quy tắc hai mức giữ khoảng 99,86% mức giảm ABA so với sign ở replication. Chênh lệch tuyệt đối với clipping là 0,000466. So sánh này chưa kiểm định tương đương, không khẳng định cách hai mức tốt hơn và không làm sai phép so với sign. Nó cho thấy một cách giải thích đơn giản cho gần toàn bộ hiệu quả. Tác giả nên nói rõ thí nghiệm phân biệt dấu với thông tin về độ lớn ở hai mức, chưa xác lập lợi ích riêng của việc ước lượng độ lớn liên tục. Nếu muốn giữ kết luận mạnh hơn, dùng phân phối có xác suất đáng kể ở nhiều mức dưới cap và thử baseline hai mức cùng quy trình hiệu chỉnh trên dữ liệu mới.

### B. ABC đạt trung bình bằng cách chuyển chi phí sang nhóm nào?

**Trang 4–7.** Protocol quy định rủi ro biên trên hỗn hợp cố định. Tuyên bố này đạt. Tôi phân rã hậu nghiệm theo việc độ dịch của clipping đạt trần 0,91533237 hay chưa. Dùng ngưỡng dung sai số thực 10⁻¹². Đơn vị ở bảng này là thành viên, không phải cặp độc lập. Không áp dụng kiểm định phân nhóm.

| Replication | Số dự báo | ΔABA | ABC harm sign | ABC harm clipping | ABC harm clipping tích phân |
|---|---:|---:|---:|---:|---:|
| Chưa chạm trần | 65.687 | −0,412811 | 0,033593 | 0,000940 | 0,000990 |
| Chạm trần | 65.385 | −0,267359 | 0,035477 | 0,070817 | 0,069849 |

Lần đầu cũng cho chi phí clipping 0,001694 và 0,066740 ở hai nhóm. Khác biệt lớn tái xuất hiện. Đó là cơ chế phân bổ rủi ro, phù hợp với nghiệm oracle, và có lẽ là một trong các kết quả thú vị nhất chưa được giải thích trong bài.

**Độ nhạy mô tả.** Với forecast f và anchor b trong dữ liệu này, chi phí tích phân gần như chính xác bằng ((f−8)²−(b−8)²)/12 vì hai giá trị cách xa biên uniform so với nhiễu 0,15. Giữ nguyên chi phí tích phân trong từng nhóm và chỉ thay trọng số nhóm chạm trần. Ở 60%, ABC harm của clipping xấp xỉ 0,04231 so với 0,03499 của sign, chênh khoảng 0,00731 vượt dung sai. Ở 75%, clipping đạt 0,05263, vượt cap. Đây là tái trọng số minh họa với policy cố định, không phải thử nghiệm trên phân phối mới hay một CI. Tỷ lệ chạm trần cũng không đồng nhất theo định nghĩa với tỷ lệ tải lớn.

**Yêu cầu.** Đưa “marginal over the fixed mixture” vào abstract hoặc sát kết luận chính. Nêu hai chi phí có điều kiện và ý nghĩa cho người đọc. Đánh dấu mọi phân tích bổ sung là exploratory. Không sửa protocol, không dùng các ngưỡng nhóm mới để đảo kết quả PASS.

### C. Phụ lục đo một bài toán gần như xác định sau chuyển trạng thái

**Trang 12, 15, 18.** [Generator dòng 198–208](first-return-v5/colab/run_colab_ultra_v1.py#L198) lấy cùng một noise cho bốn thời điểm sau chuyển trạng thái. Điều này khác với chỉ dùng chung noise giữa ABA và ABC tại thời điểm đầu. Với yᵢ = μ + aψᵢ + η và ψ₀ = 1, hai điểm đã quan sát y₀, y₂ đủ để tính y₃.

- Cosine có ψ₂ = 3/4, ψ₃ = 1/2. Dự báo y₃ = 2y₂ − y₀.
- Bursty có ψ₂ = 1/16, ψ₃ = 0. Dự báo y₃ = y₀ + (16/15)(y₂ − y₀).

Tôi dùng đúng hàm build_split trong archive trên ID cũ 810000–812047. Mỗi regime có 4.096 thành viên cho mỗi nhánh. Đây là kiểm tra cơ chế trên dữ liệu đã đánh giá, không mở holdout mới.

| Regime | MAE công thức A3 / C3 | MAE persistence A3 / C3 | MAE LoRA S4 A3 / C3 |
|---|---|---|---|
| Aligned | 4,96×10⁻⁷ / 4,69×10⁻⁷ | 0,98846 / 0,76037 | 0,05515 / 0,05292 |
| Jitter | 4,96×10⁻⁷ / 4,69×10⁻⁷ | 0,98846 / 0,76037 | 0,04911 / 0,04796 |
| Bursty | 3,48×10⁻⁷ / 3,51×10⁻⁷ | 0,24711 / 0,19009 | 0,01454 / 0,01401 |

Công thức giả sử biết dạng sóng. Mục tiêu là chỉ ra bài toán dễ đến mức nào. Persistence tái tạo đúng lỗi lookup đã lưu. Khi tắt cờ boundary, lookup dùng điểm cuối và student dùng local head. Vì thế tỷ lệ 12× và 14–17× không định danh lợi ích bộ nhớ. Mục C.5 đã có phép thử độc lập nhiễu ở pilot khác, MAE tăng 0,080 → 0,144 và 0,076 → 0,145. Nên dẫn chiếu ngay cạnh các tỷ lệ, thu hẹp hoặc bỏ câu nhấn mạnh chúng. Nếu coi đây là đóng góp chính, cần chạy cùng các cấu hình dưới nhiễu độc lập theo thời gian. Phát hiện này không làm lộ tương lai ở thời điểm dự báo đầu tiên.

## 3. Rà từng phần và mức ưu tiên sửa

### Trang 1–4 · Abstract, related work, thiết kế, định lý

- **Giữ.** Với U độc lập uniform và |D| ≤ 6, H = E[D²]/12. Cận G ≤ √(12h), ví dụ hai điểm ở h = 0,05 và chứng minh bằng độ lồi cho U đối xứng liên tục đều hợp lý. Điều kiện ngân sách nội tại làm φ′(c) > 0. Việc cho phép nghiệm đồng hạng và xử lý biên là thích hợp. Không thấy lỗ hổng làm đổ định lý chính. Có thể nói rõ sign-only là biết dấu thật với randomization ngoại sinh.
- **Sửa phạm vi §2, trang 2.** [Dòng 54](first-return-v5/paper/manuscript.tex#L54) viết khái quát rằng mỗi seed sinh ba origin phụ và file forecast dùng ID băm. [Runner chính](first-return-v5/study/clipping/run_study.py#L40) chỉ lưu regime, pair_id, member và ba dự báo, với hai đích. Tách thiết kế clipping khỏi các thí nghiệm student cũ. Công khai ID số không tự gây leakage vì hai hàm dự báo chỉ dùng b và z.
- **Làm rõ khoảng cách lý thuyết và triển khai.** Phương trình (4) cho điều kiện tối ưu của bài toán phạt với dấu đã biết. Policy ở §4.1 ước lượng dấu, dùng anchor nhiễu và plug-in, không giải phương trình này. Bài đã nói điều đó. Nên mô tả cụ thể việc oracle, clipping thực nghiệm và baseline hai mức trả lời ba câu hỏi khác nhau. Ở biên có atom, dùng subgradient như bài nêu.
- **Sức hấp dẫn học thuật.** Tác giả nên phân biệt bài toán phân bổ ngân sách với mảng adaptation được trình bày nhiều ở §1.1. Lập luận min(M,c) có họ hàng với các bài toán stop-loss và tối ưu lồi. Xem [Boonen và Han](https://arxiv.org/abs/2312.01813) như một hướng đối chiếu cấu trúc, không đồng nhất hai hàm mục tiêu. Đóng góp đáng bảo vệ là cách gắn phân bổ này với thông tin sẵn có khi cue xuất hiện và điểm yếu của thước đo ordering.
- **Đề xuất cho abstract.** “In the independent replication, magnitude-sensitive recall reduced return MAE by 35.8% relative to a constant sign step. Mean novel-load harm was equivalent within ±0.005 over the specified simulated mixture.” Giữ câu nêu lần thử đầu chưa đạt. Nếu thêm kết quả phân nhóm, gắn nhãn exploratory.

### Trang 4–7 · Bảng 1–3, Hình 1, mục 4.1–5

- **Margin ±0,005.** Được chốt trước trong [protocol](first-return-v5/study/clipping/PROTOCOL.md) với quy ước 10% cap. Mức 0,0447 ABA theo frontier là minh họa cho tải lớn không nhiễu. Chính ví dụ hai điểm lại cho gain sign bằng 0,1 trên toàn đoạn d từ 0,1 tới 2. Không thể suy ra slope đó cho thí nghiệm near-zero. Nêu cơ sở lựa chọn là dung sai thiết kế và nói rõ giới hạn diễn giải thực tế. Với CI đã có, biên đối xứng phải lớn hơn 0,00310346 mới lọt hoàn toàn nếu giữ α. Biên 0,003 sẽ trượt. Đây là phân tích độ nhạy, không đổi margin.
- **Bảng 2.** Các hàng tag mean, cosine filter và student đều quay về anchor. Dữ liệu trả lời cách một quy trình tune–verify–fallback hoạt động sau một lần chọn. Không suy ra các policy phi-zero kém hơn sign. V5 đã nói khá rõ điều này. Có thể rút bảng về hai dự báo thực sự khác nhau và đưa các scale bị loại vào chú thích.
- **Bảng 3, Hình 1.** Đúng khi mô tả trade-off. ΔABA long−sign = +0,058, ΔABC = −0,006. Hai phương pháp có chi phí khác nhau. Đường nội suy 0,4314 và 0,4251 là trên tune, nên giữ nhãn exploratory. Hai lịch train thay đổi đồng thời teacher, student, schedule và calibration. Không suy ra riêng tác dụng của KD. Nên dành hình chính cho so sánh clipping và phân bổ chi phí, chuyển đường scale lịch sử xuống phụ lục.
- **Mục 5.** Giới hạn hiện tại đúng nhưng thiếu kết luận dương đọng lại. Tôi đề nghị kết thúc bằng ba ý. Khi tất cả tải cũ vượt cap, dấu có thể đủ. Khi có nhiều tải nhỏ, chỉ một tín hiệu thô về độ lớn đã rất hữu ích trong mô phỏng. Lợi ích này có thể tập trung chi phí ABC ở nhóm tải lớn.

### Trang 8–9 · Khả năng tái lập và tài liệu tham khảo

- Đã đối chiếu một số nguồn thiết yếu, gồm [CEP đúng phiên bản v3](https://arxiv.org/abs/2506.14790v3), [Adaptive Learn-then-Test](https://proceedings.mlr.press/v267/zecchin25a.html), [TiRex-2 v2](https://arxiv.org/abs/2607.01204v2) và [Lakens](https://doi.org/10.1177/1948550617697177). Phân biệt kiểm định trên tập độc lập với bảo đảm finite-sample của phương pháp khác. Nhãn “LTT” trong báo cáo Colab không tự mang lại bảo đảm đó. Phần thân đã thận trọng hơn.
- Trong [báo cáo Colab](first-return-v5/results/colab-ultra-v1/REPORT.md) còn nhãn BF16 được ghi cố định bởi [mã xuất báo cáo](first-return-v5/colab/run_colab_ultra_v1.py#L869). Trang 10 ghi FP32 khi nạp và không có trainer precision log. Nạp trọng số và dtype khi train là hai việc khác nhau. Thêm đính chính trong README, giữ nguyên raw record. Không tuyên bố BF16 đã được xác nhận.
- Một số số liệu cũ chỉ có aggregate và digest. Ví dụ, gói có result và lock của Colab, không có toàn bộ dự báo cấp cặp của run 20 seed để tự tính lại mọi bootstrap. Trang 8 đã phân biệt mức replay. Đưa bảng ánh xạ từng bảng tới tệp nguồn và mức độ tái lập sẽ giúp đáng kể.

### Trang 10–12 · Phụ lục A, B, C.1

- **A.** Đối chiếu [metrics cùng dấu](first-return-v5/results/first-return-transfer-v2/pilot-20261208/mechanism/metrics.json). Sign 50,0%, mean 98,0%, student 77,6% với nửa điểm cho hòa. ABA MAE tương ứng 3,3613, 3,4104, 3,6470. Thứ hạng theo ordering và MAE khác hẳn. Nên báo cáo hai thước đo cạnh nhau. Ở Bảng 6–8 cần ghi cụ thể cách xử lý hòa. [Mã Colab](first-return-v5/colab/run_colab_ultra_v1.py#L830) dùng g > 0, khác quy tắc Appendix A. Gap hiển thị 0,00 có thể do làm tròn, chưa chứng minh lỗi số liệu.
- **B, phương trình (13).** bᵢ vừa chỉ boundary vừa gần trùng ký hiệu với intercept bₖ. Dùng ký hiệu khác và ghi riêng nhánh không có cue để tránh chỉ số k = 0 không định nghĩa. Làm tương tự cho (16). Với (14), mô tả rõ SmoothL1 theo beta và quy tắc hạng memory bằng 0 nếu batch không có return. Từ “orthogonal” mạnh hơn những gì hàm loss cho thấy vì encoder dùng chung.
- **B, phương trình (16).** Mô tả fallback cuối trang 11 dễ gây hiểu sai. [LookupState](first-return-v5/colab/run_colab_ultra_v1.py#L115) luôn áp template aligned khi boundary hợp lệ, kể cả jitter. Thiếu nhãn trong 96 bước đầu gây lỗi. Khi không có cue/boundary hợp lệ, code trả về quan sát cuối. Phân biệt điều này với quy ước persistence ở benchmark không có tag.
- **C.1, phương trình (18) sai hệ số.** (10) và (11) định nghĩa loss trung bình batch. [Vế phải (18)](first-return-v5/paper/manuscript.tex#L352) phải nhân 1/|B|, hoặc đổi vế trái thành đạo hàm loss riêng mẫu i. Ở điểm gãy L1 dùng subgradient. Sửa này không đảo chiều gradient hay tỷ lệ hệ số giữa hai gate cùng batch size.
- **C.1, kết luận nhân quả.** (17) đúng khi hai dự báo nằm giữa hai đích. Tỷ số 0,752/0,211 là tỷ số gate trung bình, chưa đo gradient thực sự hay chứng minh nguyên nhân duy nhất. Giá trị 0,057 trong [ablation archive](first-return-v5/results/decoupled-shift-v1/ablation_gate.json) là after_C3_native_mae, chưa đủ để gọi là MAE riêng của local head. Việc đổi từ utility sang decoupled đồng thời thay mục tiêu local, memory và đường truyền gradient. Đổi “mathematical root cause”, “causal mechanism” và “isolate” thành bằng chứng phù hợp với một giả thuyết cơ chế, hoặc bổ sung can thiệp trực tiếp có kiểm soát.

### Trang 12–18 · Phụ lục C.2–C.5, Bảng 4–9, Hình 2–4

- **C.2.** Đúng khi ghi rõ split dùng cho phát triển. Thay cue trong khi giữ nguyên target đo độ nhạy khi thông tin sai. Việc thứ hạng đảo khi xoay pha cho thấy comparator phụ thuộc template. Đừng suy rộng thành robust transfer. Làm rõ dấu của tương phản “improved ... +0.046” bằng cách ghi thứ tự phép trừ.
- **C.1 và C.3, Bảng 5 so với (15).** Bảng báo native và open gate, còn inference (15) dùng hard boundary bᵢ. Trong [mã](first-return-v5/colab/run_colab_ultra_v1.py#L406), native prediction, local và masked memory là ba output riêng. Với hard boundary, thay BCE của gate không trực tiếp thay hệ số tại inference. Ghi lại công thức dùng cho từng cột, mô tả các số 0,079 và 0,502 là diagnostic ở learned gate. Không diễn giải chúng thành hiệu quả của hard mask nếu thiếu số đo đúng nhánh.
- **C.3, Bảng 6.** (19) và giá trị 13/9 đúng với oracle. Cận ABC +0,078 của lookup jitter là tương phản với ordinary KD ở scale đã chọn. Mốc so sánh thay đổi từ ordinary KD, qua local head ở C.4 tới maintenance mean tại §4. Cùng số 0,05 nhưng ràng buộc thực tế khác nhau. Ghi comparator cho mỗi kết luận và giải thích seed được dùng lại giữa các regime. Không cộng số regime thành số mẫu độc lập.
- **C.4, Bảng 7–8.** Các shape có teacher, student và scale riêng. Không phải kiểm tra chuyển dạng chưa thấy. [paired_stats](first-return-v5/colab/run_colab_ultra_v1.py#L440) lấy trung bình qua seed trước rồi bootstrap cặp. CI mô tả 20 checkpoint cố định. Ví dụ bursty, S4−S12 = −0,09153, CI xấp xỉ −0,09239 tới −0,09070, SD chênh lệch qua seed là 0,00988. Hai đại lượng đo hai nguồn bất định khác nhau. Nên chú thích ngay dưới bảng. 20/20 dùng chung tập, không phải 20 replication độc lập. Hai scale 0,175 và 0,150 có chi phí khác nhau, như trang 18 đã thừa nhận.
- **C.5, Bảng 9.** Có direct student cùng budget 12 epoch. Chưa đủ để định danh KD ở 80 epoch. Pilot dừng theo quy tắc là thông tin hữu ích. Phép thử độc lập noise là bằng chứng phản biện mạnh nhất trong phần này, nên đưa cạnh tuyên bố hiệu quả post-transition.

### Trang 18–20 · Phụ lục D, E, Hình 5, Bảng 10–11

- **D.** 91 episode dự kiến và 0 sự kiện đủ điều kiện (§5) là hai mẫu đích khác nhau. [Design record](first-return-v5/results/confirmation-v1/run/design.json) lưu hash, tập và thời gian, chưa tự giải thích đầy đủ tiêu chí. Ghi mạch lạc thiết kế cũ dừng trước joint scoring và lý do các episode không cung cấp nhãn phù hợp. Không mô tả thành field validation.
- **E.** ETTh1 và Bitbrains đánh giá thủ tục forecasting bên ngoài. Không có cùng cue và hai nhánh nên các bảng không kiểm tra clipping. [ETTh1](first-return-v5/results/benchmark-ett/summary.json) có 359 × 30 và 179 × 60 đích khớp. [GIFT](first-return-v5/results/benchmark-gift/Chronos-2.scores.json) có 228.002/240.000 đích đủ điều kiện. Nên chuyển sang tài liệu bổ sung nếu không nối được với câu hỏi chính. Trang 20 chỉ còn Bảng 11 và kết đoạn, có thể gộp để bớt đứt mạch. Các bảng float 1–3 lần lượt chen vào đoạn trước hoặc tách câu giữa trang, cần rà lại vị trí.

## 4. Điều kiện để tôi đổi khuyến nghị

**Cần trước khi nộp**

1. Sửa (18), mô tả lookup, ID, origin, gate thực sự dùng cho Bảng 5, tên metric local/native và các từ khẳng định nguyên nhân. Nếu không đủ raw record, bỏ kết luận không kiểm chứng được.
2. Nêu rõ noise dùng chung qua thời gian và comparator sau transition. Thu hẹp các tỷ lệ 12–17× hoặc chuyển phần này sang supplement có chú thích. Tránh dùng chúng làm bằng chứng vai trò của bộ nhớ.
3. Ghi rõ lợi ích so với constant sign trên mixture hai điểm. Giải thích phân bổ ABC theo nhóm và giới hạn của calibration. Đưa đối chứng hai mức vào phân tích khám phá hoặc giải thích tại sao câu hỏi hẹp chỉ cần sign. Tách kết quả khám phá khỏi hai phép thử đã khóa.
4. Nêu rõ thiết kế được khóa cục bộ, hai đợt đánh giá riêng và mức tái lập từng nhóm kết quả. Làm gọn phụ lục để kết luận chính đọc được mà không cần phân giải nhiều biến thể.

**Chỉ cần nếu muốn kết luận rộng hơn**

Thử một phân phối liên tục hoặc nhiều mức dưới cap, một điều kiện lệch phân phối ABC hay sai tâm, và so sánh sign, hai mức, clipping theo cùng cách hiệu chỉnh. Định trước mức rủi ro, cách chọn baseline và endpoint, dùng ID mới. Nếu nhấn mạnh post-transition, đánh giá cùng checkpoint dưới noise độc lập theo thời gian. Không có lý do tăng số cặp cùng simulator chỉ để hạ p-value.

**Giới hạn của phản biện này.** Tôi đọc toàn bộ PDF và đối chiếu công thức, bảng, code, protocol và dữ liệu liên quan. Đã xác minh cả 215 tệp được lập chỉ mục khớp ZIP và workspace, chấm lại hai kết quả chính, chạy chẩn đoán trên các ID đã dùng, kiểm tra trực tiếp các phần trọng yếu ở phụ lục. Chưa train lại GPU, chưa tái tạo đầy đủ mọi bootstrap lịch sử, chưa xác minh độc lập tất cả trường thư mục hay tất cả kết quả leaderboard. Kiểm tra chéo độc lập bổ sung ở vòng này dùng cùng họ mô hình. Không mở tập giữ kín mới. Không sửa PDF, LaTeX hoặc ZIP và chưa nộp bài.
