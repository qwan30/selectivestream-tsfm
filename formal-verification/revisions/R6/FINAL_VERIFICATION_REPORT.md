# SelectiveStream v9 · R6

**C005 đã đóng. Toàn bộ kiểm chứng vẫn INCONCLUSIVE.** Bảng [66 dòng](CLAIM_TRACEABILITY.csv) có 12 KERNEL_VERIFIED/CLOSED, tăng 1 so với R5 và 3 so với baseline (C005, C040, C050). Hai dòng REFUTED theo cách đọc không hạn chế, 15 UNPROVED và 37 NOT_APPLICABLE. Các dòng chồng lấn. 54 dòng chưa đóng không đồng nghĩa với 54 lỗi.

## Kết quả mới

[Proof.full](Full.lean) chứng minh [Candidate.C005](../../extension/Crossing.lean) cho mọi luật biên độ trong miền đã khóa, kể cả luật có nguyên tử. Khi ngưỡng cắt có tác dụng, tồn tại đúng một mức nhiễu dương cho MAE bằng nhau. Cắt tốt hơn phía dưới, tuyến tính tốt hơn phía trên. Nếu cắt không có tác dụng thì hai hành động bằng nhau hầu chắc chắn và MAE trùng ở mọi mức nhiễu không âm. [Phân tích](ANALYSIS.md) nêu rõ bước tích phân, dấu, tính liên tục và phép so sánh nghiêm. Phân loại ALTERNATIVE_PROOF. Giữ nguyên kết quả của C066 và bốn bổ đề R5. Các bổ đề không tăng số claim.

[Khóa R6](R6_LOCK.json) có SHA-256 9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989. [Lượt chính](clean.log) và [bản sao độc lập](B/grade.log) đều thoát 0, kiểm tra 16 khai báo, gồm 9 proof baseline, 2 proof mới R5, 4 bổ đề R5 và C005. Mỗi lượt từ chối sáu thay đổi byte, một proof bỏ trống và một axiom giả. Chỉ propext, Classical.choice, Quot.sound xuất hiện trong các proof được duyệt. [A](A/final.md) và [B](B/final.md) cùng chấp nhận đúng bản khóa. [Kiểm tra cấu trúc](schema.log) chỉ kiểm tra schema. Lake không hỗ trợ comparator yêu cầu, nên dùng kiểm tra trực tiếp kiểu và axiom bắc cầu với Lean 4.19.0 cùng cache dependency tin cậy. Không có sandbox hay kernel thứ hai. Hai reviewer dùng cấu hình GPT-6.3 Astra Medium. Phiên chính không có công cụ đổi hoặc xác nhận model.

## Phần còn mở

C001–004, C006–007, C014–015, C042, C044, C052, C056, C060, C061 và C063 chưa đóng ở R6. [DAG](dependencies.dot) và [nghĩa vụ](../v9r27/DAG_AUDIT.md) hướng dẫn vòng sau. R6 tiếp nối năm vòng mặc định theo ủy quyền của người dùng sau tiến triển R5. [Nhật ký](decision.tsv) giữ cả các lần thử có lỗi. Xem [hướng dẫn](README.md) và [hash](SHA256SUMS.txt).

Không thay đổi 140 đầu vào và protocol. Dùng lại [kiểm chứng thực nghiệm R5](../v9r27/EMPIRICAL.md) cho 6 bảng, 12/12 quyết định Holm, hai cận p cần điều chỉnh và cách hiểu cận tin cậy. [Phụ lục](../v9r27/ADDENDUM.md) ghi thiếu script trong prompt và thiếu khóa nối thực địa. [Phản ví dụ](../../counterexamples/README.md) C033/C035 còn hiệu lực. [Đặc tả sửa riêng](../v9r27/CORRECTED_SPEC.md) chưa thay bản gốc. C006 giữ AMBIGUOUS_SPEC, [phân tích riêng](../v9r27/ANALYSIS.md) chọn mật độ cục bộ, cho nguyên tử tại 0, ±6 và bên ngoài theo quyền được giao. Cần làm rõ trong bài và quyết định biên tập hai sửa đổi. Không chỉnh manuscript.
