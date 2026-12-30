# C006 author decision · R18

## Decision

Theo quyền tự quyết được cấp trong thread kiểm chứng, chọn **local-density reading** cho C006. Mật độ được yêu cầu dương và không tăng trên `(0,6)`. Phân phối đối xứng có moment tuyệt đối hữu hạn. Cho phép nguyên tử tại `0`, `+6`, `-6` và khối lượng ngoài `[-6,6]`.

## Consequence for verification

Bản đặc tả sửa trong `revisions/R15/C006_CORRECTED_SPEC.md` là đặc tả được duyệt cho phần mở rộng. Công thức phải giữ hạng

`p/(2*sqrt(v))`, với `p = P(U=0)`,

khi atom tại 0 được phép. `revisions/R13/LoadProof.lean` chứng minh cả local variant và global specialization. Hồi quy R15 exit 0.

Câu nguyên văn trong manuscript không được sửa trong revision này. Vì câu đó thiếu hạng atom khi cho phép atom tại 0, fidelity của câu nguyên văn được ghi `INVALID_STEP`, trong khi theorem theo đặc tả sửa được ghi `KERNEL_VERIFIED`. Đây là kết quả phân biệt giữa paper-original và corrected specification.
