# SelectiveStream v9 · R12

**25 dòng đã đóng, tăng 16 so với ban đầu. Tổng thể INCONCLUSIVE.** [66 dòng](CLAIM_TRACEABILITY.csv) gồm 25 KERNEL_VERIFIED, 2 UNPROVED (C006, C007), 2 REFUTED và 37 NOT_APPLICABLE. [Registry](CLAIM_REGISTRY.md) và [DAG](dependencies.dot).

[C044](OffsetProof.lean) chứng minh phân phối có điều kiện của sai số nền bằng đẳng thức tích phân cho mọi hàm thử đo được không âm. Với V=qz, trung bình có điều kiện là −2vz/q và phương sai là 3/6976. [Lập luận](ANALYSIS.md) không bao gồm cầu phương.

[Lượt chính](clean.log) và [lượt độc lập](B/grade.log) kiểm tra 43 nguồn và 30 khai báo. Mỗi lượt loại 24 thay đổi byte và hai tiên đề cấm. [A](A/final.md) và [B](B/final.md) cùng chấp thuận [khóa](R12_LOCK.json) f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca. Chỉ propext, Classical.choice và Quot.sound. Dùng kiểm tra kiểu trực tiếp vì comparator không hỗ trợ. Xem [lệnh](README.md), [nhật ký](decision.tsv) và [R11](../R11/FINAL_VERIFICATION_REPORT.md).

Giữ [kết quả thực nghiệm](../v9r27/FINAL_VERIFICATION_REPORT.md) gồm 6 bảng và 12/12 quyết định Holm cùng các giới hạn về cận p, diễn giải cận tin cậy và nguồn gốc. C033 và C035 vẫn bị bác bỏ theo cách đọc không hạn chế. C006 còn AMBIGUOUS_SPEC ở nguyên văn.
