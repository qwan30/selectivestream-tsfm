# SelectiveStream v9 · R11

**24 dòng đã đóng, tăng 15 so với ban đầu. Tổng thể INCONCLUSIVE.** [66 dòng](CLAIM_TRACEABILITY.csv) gồm 24 KERNEL_VERIFIED, 3 UNPROVED (C006, C007, C044), 2 REFUTED theo cách đọc không hạn chế và 37 NOT_APPLICABLE. [Registry](CLAIM_REGISTRY.md) và [DAG](dependencies.dot).

[C015](QuantProof.lean) chứng minh hai cận dưới, gồm cận ổn định, và dựng lưới khả thi với cận trên khi K≥2. [Lập luận](ANALYSIS.md) áp dụng cho luật đều không nhiễu. Sửa tham chiếu đến manuscript.tex dòng 164–171, 175–180 và thêm phụ thuộc C039 trong bảng mới. Không xác nhận ví dụ số C049 bằng định lý này.

[Hai](clean.log) [lượt](B/grade.log) kiểm tra 40 nguồn và 29 khai báo. Mỗi lượt loại 21 thay đổi byte và hai tiên đề cấm. [A](A/final.md) và [B](B/final.md) cùng chấp thuận [khóa](R11_LOCK.json) f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5. Chỉ propext, Classical.choice và Quot.sound. Dùng kiểm tra kiểu trực tiếp do comparator không hỗ trợ. Xem [lệnh](README.md), [nhật ký](decision.tsv) và [R10](../R10/FINAL_VERIFICATION_REPORT.md) về khôi phục công cụ, giới hạn xác nhận model, C005 và các điều kiện của C003/C004/C042/C063.

Giữ nguyên đánh giá [thực nghiệm R5](../v9r27/FINAL_VERIFICATION_REPORT.md) gồm 6 bảng, 12/12 quyết định Holm, sai số cận p, giới hạn cận tin cậy và nguồn gốc. Phản ví dụ C033 và C035 giữ riêng với [đề xuất sửa](../v9r27/CORRECTED_SPEC.md). C006 vẫn AMBIGUOUS_SPEC ở nguyên văn.
