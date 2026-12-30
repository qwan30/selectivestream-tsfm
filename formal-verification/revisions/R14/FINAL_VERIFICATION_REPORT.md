# SelectiveStream v9 · Kết quả R13 và R14

**INCONCLUSIVE cho toàn bài. 26/66 dòng đủ điều kiện đóng, tăng 17 so với 9 ban đầu.** Có 27 dòng có chứng minh Lean, bao gồm C006 còn mở về câu chữ. Hai dòng bị bác bỏ theo cách đọc không hạn chế. 37 dòng nằm ngoài trục chứng minh. Không còn dòng UNPROVED. Trên trục review có 26 CLOSED, 1 OPEN và 39 BLOCKED. Các dòng chồng lấn và bao gồm cả nhận xét thực nghiệm, nên không thể coi 40 dòng chưa đóng là 40 lỗi.

[Bảng đầy đủ theo vị trí, khai báo, bằng chứng và kết luận](CLAIM_REGISTRY.md) · [CSV](CLAIM_TRACEABILITY.csv) · [Đồ thị](dependencies.dot) · [Đề xuất sửa theo mức độ](PAPER_CORRECTIONS.md) · [Chạy lại](README.md)

## Kết quả chính

* **C005 đóng đầy đủ.** [Proof.full](../R6/Full.lean) dùng lại C066 cho hai nhánh. Với ngưỡng binding, biểu diễn tích phân Gaussian, kiểm soát dấu của J, liên tục, tồn tại nghiệm dương và lan truyền dấu nghiêm cho thứ tự ở hai phía, suy ra duy nhất. Với nhánh còn lại, hai quy tắc trùng gần khắp nơi. Không dựa vào 1.593 lần quét số.
* **C006 mở về nguyên văn.** [Proof.unimodal và Proof.globalLoad](../R13/LoadProof.lean) chứng minh khớp chi phí và đảo thứ tự cho cả mật độ cục bộ lẫn toàn cục. Theo quyền được giao, chọn cách đọc cục bộ rộng hơn. Cho phép nguyên tử ở 0, ±6 và ngoài đoạn. Khi p=P(U=0)>0, dòng 39 thiếu p/(2√v). Giữ AMBIGUOUS_SPEC và INVALID_STEP trên nguồn. [Công thức và ví dụ](../R13/CORRECTED_SPEC.md) chờ biên tập, chưa thay bản thảo.
* **C007 đóng phần lõi đã đăng ký.** [Proof.optimum](OptimalProof.lean) chứng minh tồn tại chính sách thỏa phương trình và khớp ngân sách, lõm nghiêm, tốt hơn hai đối chứng ở nhiễu dương, tối ưu duy nhất gần khắp nơi và hội tụ bình phương trung bình ở cả hai đầu. [Phần bổ trợ](SUPPLEMENT.md) kiểm tra tay hệ số duy nhất, đạo hàm và sai số đều. Không tính các kết quả phụ hay số liệu trong hình là khai báo Lean mới.
* Các dòng đóng thêm còn lại là [C040, C050](../v9r27/FINAL_VERIFICATION_REPORT.md), [C001, C002, C014, C052, C060, C061](../R8/FINAL_VERIFICATION_REPORT.md), [C056](../R9/FINAL_VERIFICATION_REPORT.md), [C003, C004, C042, C063](../R10/FINAL_VERIFICATION_REPORT.md), [C015](../R11/FINAL_VERIFICATION_REPORT.md), [C044](../R12/FINAL_VERIFICATION_REPORT.md). Các báo cáo trước mô tả đúng thời điểm riêng. Bảng R14 thay cho trạng thái cũ.

## Bằng chứng và giới hạn

[Khóa chung](R14_LOCK.json) 1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7. [Lượt chính](clean.log) và [lượt độc lập](B/grade.log) đều có bốn mã thoát 0, 48 tệp, 33 khai báo gồm chín chứng minh gốc và các bổ đề, 29 thay đổi byte bị chặn và hai đối chứng tiên đề bị từ chối. Reviewer B kiểm tra 397 đầu vào trước và sau. [A](A/final.md) và [B](B/final.md) cùng duyệt đúng bản khóa. Lean 4.19.0, Python 3.12. Comparator không hỗ trợ, thay bằng kiểm tra đúng kiểu và tiên đề bắc cầu, chỉ cho phép propext, Classical.choice và Quot.sound. Tin cậy bộ công cụ và cache chung. [Kiểm tra schema](schema.log) chỉ xác nhận cấu trúc.

Hai reviewer dùng GPT-6.3 Astra Medium. Phiên chính không có công cụ đổi hay xác nhận model. Sau 5 vòng mặc định, tiếp tục theo ủy quyền với kết quả mới ghi theo từng revision. [Sự cố R10](../R10/RECOVERY.md) đã khôi phục chính xác runner trước build. Hai lần thử bị chặn chỉ có tường thuật, không dùng để duyệt. Hai thư mục tạm cũ tmp8rwps1in, tmpu4g4hh2c còn giữ nguyên do chứa junction. Không sửa bản thảo, raw data, holdout, protocol hay khóa cũ.

## Nghĩa vụ còn lại

**C033 và C035 vẫn REFUTED** trong miền không hạn chế. Xem [phản ví dụ](../../counterexamples/README.md), [đề xuất riêng](../v9r27/CORRECTED_SPEC.md) và [hồi quy](../v9r27/regression_R5.log). Cần thu hẹp tuyên bố bao hàm và thêm điều kiện khả tích, hoặc đưa ra phát biểu mới để kiểm chứng riêng.

[Đối soát 37 dòng](../v9r27/EMPIRICAL.md) và [phụ lục nguồn](../v9r27/ADDENDUM.md) giữ nguyên. 140 đầu vào được kiểm tra, tái lập 6 bảng và 12/12 quyết định Holm. Hai cận p cần sửa làm tròn. Cận Student xấp xỉ cho trung bình không bảo đảm từng lần fit. Thiếu khóa nối, nhãn thực địa độc lập và một script trong phần trích lịch sử nên không thể xác minh toàn bộ nguồn gốc. Không có lần chạy lại holdout. Các điểm này cần bằng chứng lịch sử hoặc dữ liệu mới, không giải quyết bằng biên dịch thêm.
