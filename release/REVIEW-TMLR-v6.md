# Review TMLR v6 · Magnitude resolution in first-return forecasting

**Khuyến nghị nội bộ · Leaning Accept trong phạm vi oracle và mô phỏng.** Bản này có thể gửi phản biện sau khi các tác giả kiểm tra và duyệt nội dung. Không có bảo đảm chấp nhận. Chưa gửi lên OpenReview. Tài liệu này ở ngoài gói ẩn danh.

[PDF v6](first-return-v6/paper/manuscript.pdf) · [Gói bằng chứng](selectivestream-first-return-v6-tmlr.zip) · [Nguồn Overleaf](selectivestream-first-return-v6-overleaf.zip) · [Protocol](first-return-v6/study/clipping/RESOLUTION.md) · [Kết quả gốc](first-return-v6/results/resolution/metrics.json) · [Ước lượng mô tả](first-return-v6/results/resolution/pointwise.json)

## Nhận xét theo hai tiêu chí TMLR

**Bằng chứng có thuyết phục không? Có, trong phạm vi đã định.** Điểm thuyết phục nhất là kết quả đảo chiều tùy loại tải. Trên hai điểm tách biệt, một bit thông tin về độ lớn đã đủ cho mức cải thiện gần với clipping. Với tải liên tục, phần lợi ích của clipping tập trung ở những quan sát chưa chạm trần. Thu hẹp phân phối tải mới có thể làm mất giới hạn chi phí ngay cả khi chất lượng dự báo tải cũ vẫn tốt. Bằng chứng này đủ để bảo vệ kết luận hẹp của bài.

**Độc giả có lý do quan tâm không? Có.** Bài phân biệt giá trị của việc nhớ hướng, nhớ nhóm độ lớn và nhớ một trị số liên tục. Cách giữ nguyên dự báo và chấm trên hai nhánh chỉ ra cái giá của việc tin vào tín hiệu lịch sử. Tác giả cho thấy chi phí bình quân tốt vẫn có thể che khuất một nhóm chịu chi phí cao.

**Tác động và rủi ro.** Không có đánh giá trên người trong thử nghiệm chính. Không nên dùng ngưỡng 0,05 trong simulator như cam kết cho từng dịch vụ thực. Mục 5 và phụ lục D đã giới hạn cách hiểu này. [Tiêu chí của TMLR](https://jmlr.org/tmlr/acceptance-criteria.html) và [mẫu phản biện](https://jmlr.org/tmlr/reviewer-guide.html) là cơ sở đánh giá.

## Khóa thiết kế và kiểm chứng

- Dữ liệu CPU mới hoàn toàn dùng seed gốc 860601 với các luồng riêng cho từng khối và thành phần. Có 65.536 cặp calibration, 32.768 cặp verification và 294.912 cặp evaluation, tổng cộng 393.216 cặp. Tập đánh giá cho 589.824 dự báo theo thành viên mỗi phương pháp chung. Mỗi dự báo được chấm ở cả hai nhánh.
- Protocol và code khóa trước hiệu chỉnh. Sau kiểm tra độc lập, tham số và dự báo cho cả bảy khối được khóa trước khi sinh target. Đây là bằng chứng cục bộ theo SHA-256. Không có đăng ký công khai hoặc bên thứ ba giữ dữ liệu.
- [Đăng ký](first-return-v6/results/resolution/registration.json), [bản khóa](first-return-v6/resolution-freeze.json), [đánh giá phương pháp](first-return-v6/results/resolution/method-review.json), [cam kết trước khi sinh target](first-return-v6/results/resolution/commit.json).
- Có đúng một phép thử chính mới ở khối 85. Điều kiện ABA là cận trên 95% dưới 0 so với baseline hai mức. Mốc −0,01 chỉ tham khảo. Mốc −0,05 của thử nghiệm sign cũ giữ nguyên ở phụ lục B. Không được mô tả kết quả −0,02854 là đạt mốc −0,05. ABC vẫn kiểm định tương đương hai phía ±0,005 và hai trần riêng 0,05.
- Kiểm toán thống kê độc lập xác nhận hai bộ hiệu chỉnh, hai tập verification, TOST, kết quả bảy khối và 480 giá trị ước lượng kèm khoảng tin cậy. Các khoảng của trung bình có điều kiện dùng tuyến tính hóa tỷ số sau chấm điểm, tính trên cặp. Không có kết luận kiểm định xác nhận cho nhóm nhỏ hay stress test.
- Đã giải nén gói riêng và chạy lại tính tham số, tái sinh dự báo, tái sinh target, tái tính score, đối chiếu ma trận, dựng bảng và PDF. Mã băm PDF khi biên dịch từ nguồn Overleaf và từ gói đầy đủ giống nhau. Cả 233 mục của danh mục tệp đều khớp. Không huấn luyện lại các mô hình GPU lịch sử.

## Kết quả cần bảo vệ trước reviewer

| Tập mới | Cặp | ABA hai mức | ABA clipping | ΔABA | ABC harm clipping và CI 95% |
|---|---:|---:|---:|---:|---|
| Liên tục, chính | 65.536 | 0,27037 | 0,24184 | −0,02854 | 0,03650 [0,03485 đến 0,03816] |
| Hai điểm 50% | 65.536 | 0,61177 | 0,61442 | +0,00265 | 0,03597 [0,03369 đến 0,03825] |
| Tải lớn 25% | 32.768 | 0,37642 | 0,37953 | +0,00312 | 0,01866 [0,01595 đến 0,02137] |
| Tải lớn 60% | 32.768 | 0,70912 | 0,71139 | +0,00227 | 0,04311 [0,03988 đến 0,04634] |
| Tải lớn 75% | 32.768 | 0,85036 | 0,85263 | +0,00228 | 0,05151 [0,04845 đến 0,05458] |
| Tâm giả định 8,15 | 32.768 | 0,33844 | 0,33212 | −0,00632 | 0,03336 [0,03042 đến 0,03630] |
| Tải mới đều trên [−4,4] | 32.768 | 0,27005 | 0,24065 | −0,02940 | 0,05350 [0,05105 đến 0,05595] |

ΔABA là clipping trừ hai mức đã hiệu chỉnh. Với tải liên tục, CI 95% ΔABA từ −0,029135 đến −0,027939. Chênh lệch ABC là −0,000548, CI 90% từ −0,001153 tới +0,000058. TOST p xấp xỉ 5,92 × 10⁻³⁴. Cận trên harm lần lượt là 0,03816 cho clipping và 0,03880 cho hai mức. Tương đương trong dung sai không có nghĩa clipping cải thiện ABC. Với tải lớn 75%, ước lượng vượt trần nhưng CI cắt trần. Khi thu hẹp phân phối ABC, CI vượt trần hoàn toàn. Cả hai là mô tả định trước.

## Review toàn văn và đối chiếu P0/P1

| Vị trí | Điểm được kiểm tra | Kết luận |
|---|---|---|
| Trang 1 | Abstract, động cơ, liên hệ nghiên cứu trước | Phân biệt bằng chứng oracle và dữ liệu nhiễu, nêu giới hạn trường hợp 75%. Chưa tuyên bố ưu thế ngoài simulator. |
| Trang 2–3 | Cận sign, nghiệm clipping, cận hai mức | Hướng bất đẳng thức đúng. Với L=1,5 và h=0,035, c≈0,810129, c²/(96L)≈0,004558. Nghiệm là cận dưới lý tưởng, không thể so trực tiếp với CI thực nghiệm. |
| Trang 3–4 | Dữ liệu, calibration, verification, contrast | Mô tả rõ cặp, hai strata và biến quan sát. Hai quy tắc có cùng nguồn và ngân sách. Mô hình hai mức tối ưu một proxy trên prefix. |
| Trang 4–6 | Bảng 1–3, Hình 1 | Đã thêm cả comparator hai mức hiệu chỉnh và bit cố định. Các kết quả đảo chiều được giữ. Phân nhóm mới có 65.582 và 65.490 thành viên ở mẫu hai điểm. ABC harm tương ứng 0,00075 và 0,07123. Trần là giới hạn bình quân. |
| Trang 6–7 | Giới hạn, reproducibility và tài liệu | Có khai báo hỗ trợ AI. Phân biệt các thử nghiệm lịch sử chỉ còn aggregate. Cần tác giả xác nhận nội dung và hồ sơ nguồn trước khi nộp. |
| Trang 8, A | Settings, bảng đủ các policy, CI | Có nêu mục đích mô tả, kiểm định chính duy nhất ở §3. Khoảng theo nhóm giữ cặp và được mô tả là bổ sung sau chấm điểm. |
| Trang 9–11, B | Sign gốc, replication, fallback và student | Giữ lần trượt đầu. Không gộp hay xóa kết quả. Tách pilot khỏi kiểm định mới và phân biệt ABA margin cũ. So sánh student có ABC khác nhau. |
| Trang 12–13, C | GRU, Eq. (18) v5, gate, lookup, noise | Công thức gradient nay là (5), đã có 1/|B|. Bỏ diễn giải nguyên nhân duy nhất. Phân biệt native, open và hard boundary. Chú thích strict wins và half ties, bootstrap pair và biến thiên seed. Nêu lookup dùng template cố định khi jitter. Thay tỷ lệ 12–17× bằng giải thích ngoại suy và đối chiếu independent noise. |
| Trang 13, D | Field eligibility | Tách 91 episode dự kiến khỏi 0 sự kiện có đủ nhãn. Chuyển kiểm tra benchmark phụ sang archive. |
| README và REPLAY | Tính chính xác của supplement | Đã chú thích BF16 hardcode, giới hạn LTT, dạng ID, phạm vi replay, chỉ dẫn ma trận và lộ trình tái lập. |

## Điểm yếu còn lại và trả lời dự kiến

**1. Baseline hai mức có bị chọn yếu?** Grid dùng sai số giữa step và tín hiệu quan sát, không phải minimizer của MAE có noise. Kiểm tra mô hình hậu nghiệm sau khi khóa kết quả, chỉ trong báo cáo nội bộ, không dùng target giữ kín. Lấy A đều có dấu trên [−1,5,1,5], x|A có SD 0,30/√48, sai số return trừ anchor có SD √(0,15²+0,25²/12). Tích phân folded-normal qua Gauss–Legendre 256 và 512 nút, bỏ qua làm tròn và đuôi Gaussian rất xa. Đặt bước cao để E[d²]=0,42 và tối ưu ngưỡng cùng bước thấp từ ba khởi điểm. Các nghiệm hội tụ quanh t=0,67891, thấp=0,27314, cao=0,83999 và ABA 0,270320. Giữ ngưỡng và bước thấp đã fit rồi đưa về cùng chi phí lý tưởng cho ABA 0,270554, chênh khoảng 0,000234. Sự khác biệt nhỏ so với 0,02854. Đây là kiểm tra nhạy số học, không chứng minh tối ưu toàn cục. [Kết quả từng lượt](first-return-v6/review/noisy-sensitivity.json) theo thứ tự ngưỡng, bước thấp, bước cao, ABA và chi phí.

**2. Mức độ tổng quát.** Biết dạng sóng, cue, thời điểm đỉnh và gần đúng tâm là giả thiết mạnh. Jitter nguyên chu kỳ không thay đổi kỳ vọng của proxy. Kết quả sai tâm làm lợi thế co đáng kể. Không có bằng chứng chuyển sang workload thực hay bảo đảm theo dịch vụ. Đây vẫn là lý do chính reviewer có thể đánh giá đóng góp hẹp.

**3. Lý thuyết và thực nghiệm.** Cận mới chỉ cho oracle biết dấu và magnitude, còn phép đo có sai số lịch sử và target. Đừng quảng bá kiểm định như xác nhận trực tiếp giá trị cận. Một hướng mở rộng là K mức cố định, bằng cùng lập luận về tổng lập phương độ dài K khoảng. Phần đó chưa nằm trong claim v6.

**4. Độ chắc chắn.** Các khoảng có điều kiện trên một lần fit. Việc lặp calibration hoặc thay oracle noise sẽ trả lời câu hỏi mới. Không có cơ sở tăng thêm mẫu để hạ p-value hiện tại. Các thí nghiệm cũ thiếu dữ liệu GPU cấp cặp vẫn chỉ nên được đọc như bối cảnh. Chưa kiểm chứng từng trường của mọi trích dẫn.

**Phán quyết cuối về khoa học.** Tôi sẽ nghiêng về chấp nhận với phạm vi hiện tại. V6 giải quyết được hai phản đối chính của v5 bằng đối chứng có sức cạnh tranh và các tình huống sai lệch có thể thất bại. Nếu reviewer đòi hỏi tác động triển khai hoặc định lý tối ưu cho quan sát nhiễu, cần giữ nguyên ranh giới claim. Tránh mở rộng chúng trong rebuttal.
 
## Kiểm tra gói cuối

[Biên bản xác minh](first-return-v6/verification.json) · [Phản biện chéo trên gói sạch](first-return-v6/review/external-final.txt). Kiểm tra ẩn danh, PDF, 91 tệp bằng chứng, URL được khai báo và sự nhất quán của gói đều đạt. Phản biện chéo hoàn tất sau khi nối lại phiên hết thời gian. ZIP bổ sung 68.236.463 byte. Không có thao tác gửi bài.
