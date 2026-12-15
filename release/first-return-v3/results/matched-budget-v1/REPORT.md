# SelectiveStream — huấn luyện lâu hơn có vượt quy tắc nhớ dấu?

**Kết quả ngày 08/12/2026.** Khi tải cũ quay lại, lịch dài giảm 0,1083 MAE so với lịch ngắn. Quy tắc nhớ dấu vẫn đạt lỗi thấp nhất trong năm phương pháp, tốt hơn mô hình dài 0,0577 MAE. Khi tải mới xuất hiện, mô hình dài tốt hơn quy tắc dấu 0,0060 MAE. Như vậy, ngân sách huấn luyện có tác dụng, nhưng lịch dài vẫn trượt tiêu chí chính để mở rộng nghiên cứu mô hình trên hai nguồn cosine. [Bản thảo 16 trang](../../paper/manuscript.pdf) · [Giao thức](../../study/matched-budget-v1/PROTOCOL.md)

## Thiết kế và kết quả

ABA là lần dự báo đầu ngay khi tải cũ quay lại sau bảo trì. ABC là lần dự báo cùng thời điểm, cùng lịch sử và cùng tag thông báo, nhưng tải mới xuất hiện. Mỗi phương pháp đưa ra một dự báo cho cả hai khả năng. MAE thấp hơn nghĩa là tốt hơn. Mọi phương pháp cộng hiệu chỉnh vào trung bình 12 quan sát bảo trì cuối. Hai quy tắc theo tag dùng mức nền mô phỏng 8 để tính độ lệch lịch sử. Student cũng dùng 8 khi chuẩn hóa đầu vào.

Hai nhánh dùng cùng 640 cặp huấn luyện, cùng trọng số nền Chronos-2, cùng khởi tạo adapter và cùng năm seed student. Hai lịch thay đổi đồng thời số bước teacher và số epoch student. Mỗi phương pháp chọn một hệ số trên 1.024 cặp, kiểm lại đúng hệ số đó trên 1.024 cặp độc lập, rồi giữ cố định. Cả bốn hệ số đều vượt qua bước kiểm. Tập đánh giá gồm 1.024 cặp cosine thẳng pha và 1.024 cặp cosine lệch pha, tất cả mới theo mã cặp. Đã lưu 4.096 dự báo trước khi chấm hai kết cục. [Bản khóa và hệ số](run/freeze.json) · [Biên bản phản biện thiết kế](run/review.json) · [Biên nhận chấm](score-receipt.json)

| Phương pháp | Hệ số đã khóa | MAE khi tải cũ quay lại | MAE khi tải mới xuất hiện | Cận trên 99% khi kiểm hệ số¹ |
|---|---:|---:|---:|---:|
| Trung bình cuối bảo trì | 0 | 3,9863 | 2,9487 | — |
| Nhớ dấu theo tag | 0,500 | **3,4863** | 2,9684 | +0,0298 |
| Nhớ trung bình theo tag | 0,225 | 3,5381 | 2,9632 | +0,0286 |
| Student ngắn, 200 bước / 12 epoch | 0,200 | 3,6522 | 2,9677 | +0,0345 |
| Student dài, 800 bước / 80 epoch | 0,125 | 3,5440 | 2,9624 | +0,0270 |

¹ Cận trên một phía của mức tăng MAE trên ABC so với dự báo nền, tính ở tập kiểm độc lập. Ngưỡng đặt trước là +0,045. Hai cột MAE dùng tập đánh giá cuối.

| So sánh có ghép cặp, phương pháp trái trừ phải | ΔABA [khoảng 95%] | ΔABC [khoảng 95%] |
|---|---:|---:|
| Dài trừ nhớ dấu, tiêu chí chính | +0,0577 [+0,0542; +0,0612] | −0,0060 [−0,0094; −0,0026] |
| Dài trừ ngắn | −0,1083 [−0,1247; −0,0920] | −0,0053 [−0,0090; −0,0017] |
| Dài trừ nhớ trung bình | +0,0058 [+0,0048; +0,0068] | −0,0008 [−0,0017; +0,0002] |

Tiêu chí chính yêu cầu cận trên của ΔABA dài trừ dấu ≤ −0,05. Giá trị quan sát là +0,0612, trượt điều kiện này. Ba điều kiện về tải mới đều đạt. Cận trên của ΔABC dài trừ dấu là −0,0026, dưới mức +0,01. Cận trên của ΔABC so với nền là +0,0180 cho mô hình dài và +0,0231 cho quy tắc dấu, đều dưới mức +0,05. Hai phương pháp tiêu tốn mức rủi ro thực tế khác nhau trên ABC. So sánh chỉ áp dụng ở hai hệ số đã khóa.

Mô hình dài có lỗi ABA cao hơn quy tắc dấu ở cả năm seed. Chênh lệch trung bình tập con là +0,0538 trên cosine thẳng pha và +0,0616 trên cosine lệch pha. Các khoảng dùng 10.000 lượt bootstrap theo cặp, phân tầng theo kiểu tải, sau khi lấy trung bình theo thành viên và seed. Chúng có điều kiện trên hai teacher, mười student và các hệ số đã chọn. Nghiên cứu chưa đo độ biến thiên nếu lấy mẫu huấn luyện mới hay thay teacher. [Đủ số liệu, từng seed và từng kiểu tải](run/metrics.json)

## Đóng góp cho bài báo

Trong mô hình lý tưởng với mức nền và dấu đã biết, biên độ tải quay lại có trị tuyệt đối ít nhất 2, dự báo dịch tối đa 6 đơn vị, tải mới có độ lệch độc lập và đều trên [−6, 6], chi phí kỳ vọng trên ABC bằng E[D²]/12 cho độ dịch D. Do đó với chi phí tối đa h, lợi ích trên ABA không vượt quá √(12h). Một độ dịch cố định theo dấu đạt đúng cận này khi 0 ≤ h ≤ 1/3. Tại h = 0,05, lợi ích tối ưu là 0,7746 MAE. Trong thí nghiệm, nền dự báo được ước lượng từ quan sát có nhiễu, dấu được suy ra từ lịch sử, và điều kiện về ABC được kiểm bằng mẫu hữu hạn. [Chứng minh](../../paper/sign-bound.tex) · [Kiểm số trên 249 độ dịch](../../study/matched-budget-v1/bound-check.json)

**Quyết định đầu tư.** Dừng tăng số epoch hoặc seed trên hai nguồn này. Bài báo hiện giải thích được khi nào nhớ hướng thay đổi đã đủ và đo được cái giá khi áp dụng ký ức sai lúc. Câu hỏi mô hình có thắng trên **kiểu tải chưa từng thấy, không được huấn luyện lại** vẫn mở. Nếu có telemetry phù hợp, hướng kế tiếp là khóa phân hoạch theo dịch vụ hoặc deployment, chỉ dùng các tag và thông báo thực sự có trước thời điểm dự báo, rồi so mô hình cố định với quy tắc nhớ dấu. Bước đầu cần kiểm tra sự có mặt và thời điểm của các trường sự kiện trong dữ liệu.

## Chi phí và tái lập

Hai nhánh hoàn chỉnh chạy trên một RTX 4050 Laptop GPU trong 684,2 giây, dùng 0 CU Colab. Lượt cục bộ đầu tiên bị gián đoạn khi huấn luyện nhánh dài. Cả hai nhánh được chạy lại trước khi hiệu chỉnh. Adapter và năm checkpoint của nhánh ngắn khớp từng byte giữa hai lượt. Pilot nguồn trước đó dùng 0,17 CU. Với lần thử Colab của riêng nghiên cứu tiếp nối, mất xác thực khiến số dư cuối và trạng thái tắt máy chưa xác minh được. Runtime đã được đặt hẹn tự trả sau 45 phút. [Chi phí và môi trường](compute_receipt.json) · [Bằng chứng lần chạy lại](local-retry.json) · [Nhật ký đóng Colab](colab-closure.json)

Một lượt kiểm độc lập bằng AI đối chiếu 324 điểm trên lưới hiệu chỉnh trước khi mở tập đánh giá. Sau khi chấm, một lượt kiểm AI khác tính lại các MAE, khoảng, kết quả theo kiểu tải và theo seed từ bảng dự báo và nhãn. Đối chiếu lịch sử trên PDF cũng xác nhận 35 hàng hoặc phép so và 11 mã băm nguồn. [Kiểm số độc lập](numeric-review.json) · [Kiểm PDF](historical-final-check.json) · [Hướng dẫn tái lập trên CPU](../../study/matched-budget-v1/REPLAY.md)
