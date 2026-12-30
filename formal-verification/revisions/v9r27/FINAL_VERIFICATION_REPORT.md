# SelectiveStream v9 · kết luận kiểm chứng R5

**INCONCLUSIVE cho toàn bài. Đóng thêm 2 dòng, từ 9 lên 11 trên 66 dòng chồng lấn.** C040 và C050 đã qua Lean và hai reviewer. C005 có lập luận giải tích cho toàn miền và bốn bổ đề Lean mới. Chưa có chứng chỉ Lean cho định lý đảo thứ tự đầy đủ. Không phát hiện phản ví dụ cho C005. Giới hạn năm vòng sửa đã đạt.

Bản nguồn *When does shrinkage beat clipping? A scalar model of first-return forecasting*, 16 trang, release/first-return-v9. SHA-256 PDF 25154f220a9b942653a7a589c3db201c9e73a69215870dcd39df4ce1d1be50b5. [Baseline](baseline.log) và [đối chiếu cuối](after.log) tái kiểm tra 140 đầu vào và số liệu của registry cũ. [Registry mới](CLAIM_TRACEABILITY.csv) giữ cả thông tin baseline. Xem [bảng đối chiếu](CLAIM_REGISTRY.md) và [đồ thị](dependencies.dot). Các cạnh biểu thị phụ thuộc hoặc bối cảnh của claim trong paper, không thay cho dependency của kernel. Các cạnh đứt là bổ đề từng phần.

|Trục proof|Ban đầu|R5|
|---|---:|---:|
|KERNEL_VERIFIED và CLOSED|9|11|
|REFUTED theo phát biểu không hạn chế|2|2|
|UNPROVED|18|16|
|NOT_APPLICABLE|37|37|

Có 28 dòng toán học và 1 dòng thuật toán. 55 dòng chưa đóng không tương ứng với 55 lỗi. Không có lập luận gốc hoàn chỉnh nào được đối chiếu từng bước trong Lean. Mười một chứng chỉ được phân loại ALTERNATIVE_PROOF. Không có định lý tổng hợp cấp release nào được nâng lên chỉ nhờ các bổ đề. Trục thực nghiệm giữ 5 REPRODUCED, 18 PARTIALLY_REPRODUCED, 2 NOT_REPRODUCED, 41 NOT_TESTABLE, trong đó có dòng ngoài phạm vi thực nghiệm. Tệp report.json ánh xạ hai nhãn PARTIALLY_REPRODUCED và NOT_TESTABLE thành PARTIAL và INCONCLUSIVE theo schema của công cụ.

## Những gì được chứng nhận

|Nguồn|Kết quả và phạm vi|
|---|---|
|C040 · crossing.tex 31|[Proof.single](SingleProof.lean) cho một độ lớn dương m với P(M=m)>0 và có thể có khối lượng tại 0. Với mọi c≥0, slope=min(m,c)/m, hai hành động bằng nhau hầu chắc chắn và MAE bằng nhau ở mọi s≥0. C041 về lịch sử nhiễu là dòng khác.|
|C050 · empirical.tex 8–9|[Proof.shift](ShiftProof.lean) cho phép dịch đồng thời lịch sử, baseline và mục tiêu. Hai mảng residual giữ nguyên nên phép fit dựa trên chúng giữ tham số, dự báo dịch tương ứng và excess bất biến. Chỉ xét số thực và miền fit thành công.|
|C026–032, C039, C066|Cả 9 chứng chỉ cũ được dựng lại. C066 bao phủ nhánh không binding, slope, năng lượng, Δ(0) và moment dư.|
|C005 · crossing.tex 3–29|[Proof.shape, symmRisk, ratio, root](StepsProof_R5.lean) kiểm tra thứ tự hiệu phần dương, ghép đối xứng, tỉ số trọng số và IVT với điều kiện truyền dấu. Đây là bốn bổ đề, không phải bốn claim mới.|

[Chứng minh trên giấy](ANALYSIS.md) cho Δ(s)=E J(s|N|) và biểu diễn tích phân với trọng số Gaussian. Điểm cắt dấu của J có thể nằm trong đoạn bằng 0. Tính âm nghiêm đến từ lân cận 0. Cần nối các kết quả Lean qua tính khả tích, Fubini, đối xứng và đổi biến nửa chuẩn, dấu của kỳ vọng, liên tục, giới hạn và so sánh tích phân nghiêm. Proof.full chưa tồn tại. Không tính 1.593 lần quét số là chứng minh.

## Phát hiện cần xử lý

1. **Major, C033 và C035.** Giữ nguyên [phản ví dụ](../../counterexamples/README.md). Hai nghiệm cap .07 và .99 cùng cho harm .035, slope 174/175 trên batch 8.192 quan sát. D(x)=1/|x| ngoài 0 và D(0)=0 cho hai MAE vô hạn. [Đề xuất riêng](CORRECTED_SPEC.md) chỉ phát biểu kết quả hữu hạn trên 128 batch và yêu cầu E|D| hữu hạn. Dùng [regression_R5.py](regression_R5.py) và [log](regression_R5.log) thay cho đường dẫn regression.py lịch sử trong đề xuất. Chưa thay chuẩn gốc.
2. **Major, C006.** Theo ủy quyền, phân tích riêng miền mật độ cục bộ trên (0,6), cho phép nguyên tử ở 0, ±6 và ngoài khoảng. Hạng cần cộng vào g′ là P(U=0)/(2√v). Cách đọc rộng vẫn cho đảo thứ tự theo chứng minh tay. Câu chữ gốc AMBIGUOUS_SPEC, draft toàn cục không bị sửa. Tác giả cần chỉ rõ miền khi chỉnh paper.
3. **Major, C022, C024, C065.** Cả hai prompt review cũ thiếu analysis/figure.py trong phần trích, có 11/12 script. ZIP vẫn chứa tệp. 293 hash artifact khớp và 234 tệp archive trùng nguồn. Không suy ra mọi artifact đã được xác minh độc lập. [Chi tiết](ADDENDUM.md).
4. **Major, C017, C034, C038.** Nguồn thực địa thiếu khóa nối và nhãn độc lập, số 0 trong script được gán sẵn. Không chuyển giá harm từ mô hình periodic sang plateau. Cận trên .03612 và .03596 là cận tin cậy Student xấp xỉ cho trung bình. Có 22 và 21 lần vượt .05 trong 256 fit.
5. **Minor, C018, C019, C036, C037.** Cả 6 bảng và 12/12 quyết định Holm được tái lập. Hai cận trên ghi quá thấp. Đề xuất ≤5.48×10⁻²² và ≤3.03×10⁻¹¹. Margin giảm khi đổi sang Laplace ở 5/6 cặp. [Đối soát thực nghiệm](EMPIRICAL.md) và [kiểm tra bổ sung](ADDENDUM.md).

## Phần còn mở và giới hạn

C001–004, C005–007, C014–015, C042, C044, C052, C056, C060, C061 và C063 còn UNPROVED. [Bản đồ nghĩa vụ](DAG_AUDIT.md) phân biệt lập luận tay, điều kiện cần và miền của draft. Cần ngân sách mới nếu tiếp tục sửa proof sau R5. Cần quyết định biên tập về đề xuất C033/C035 và cách ghi miền C006. Lịch sử preregistration, tính biệt lập của reviewer và khả năng áp dụng ngoài mô phỏng chưa thể chứng thực từ tệp cục bộ.

Hai reviewer được cấu hình gpt-6.3-astra medium, ngữ cảnh tách biệt. Phiên chính không có công cụ đổi hoặc xác nhận model của chính nó. Không thực hiện review cross-vendor mới. Lean 4.19.0 và Lake 5.0.0 không hỗ trợ lệnh comparator đã yêu cầu. Dùng fallback kiểm tra Prop đã khóa, kiểu và axiom bắc cầu với cache dependency dùng chung. [Log chính](R5.log) và [log độc lập](B/R5-grade.log) đều thoát 0, qua 15 declaration và 6 đối chứng âm. [A](A/final.md) và [B](B/final.md) chấp nhận đúng hash R5. [Kiểm tra cấu trúc](report_gate.log) chỉ xác nhận schema và coverage.

[Hướng dẫn chạy lại](README.md) · [Lịch sử và khóa](HISTORY.md) · [Nhật ký quyết định](decision.tsv) · [Hash bằng chứng](SHA256SUMS.txt)
