# R17 · Final verification report

## Kết luận

SelectiveStream v9 (`release/first-return-v9`) vẫn **INCONCLUSIVE cho toàn bài**. Vòng R17 đã kiểm tra lại các khóa, clean build Lean, hồi quy C006, tái lập bảng và hai reviewer độc lập. Không có thay đổi nào vào manuscript, raw data, holdout, protocol hoặc các khóa cũ.

## Kết quả đã chạy lại

- R14, R15 và R16 SPEC_LOCK đều `LOCK_MATCH` lần lượt 17/17, 12/12 và 20/20.
- R17 SPEC_LOCK mới `LOCK_MATCH` 14/14, digest `60fc07afdfac185812ca952d8e67a42f23f4727b28c76ce5e2cfbb791152e810`.
- Lean clean build exit 0. `#print axioms` chỉ ghi nhận `propext`, `Classical.choice`, `Quot.sound`.
- C006 corrected regression exit 0 với thông báo `PASS corrected C006 atom and global regression`.
- `py -3.12 -B scripts/tables.py` exit 0. Sáu bảng, 72 component p-values và 12 adjusted values khớp. Cảnh báo về rounded maximum không phải strict upper bound được giữ nguyên.
- Hai reviewer R17 bổ sung đã kiểm tra các lock và bằng chứng. A2 phản biện có bằng chứng rằng `evidence/R16` tồn tại và khớp 20/20. B2 chấp nhận audit với các chỉnh sửa diễn giải.

## Trạng thái claim

Giữ nguyên trạng thái bàn giao R14/R16. Có 27 claim `KERNEL_VERIFIED`, 26 `CLOSED`, C006 nguyên văn `OPEN`, 39 `BLOCKED`, 37 `NOT_APPLICABLE`; C033 và C035 vẫn `REFUTED` theo cách đọc không hạn chế. Không claim nào được nâng trạng thái trong R17.

## Blocker còn lại

1. Tác giả phải chọn local hoặc global density cho câu C006 nguyên văn và chấp nhận công thức có hạng atom khi cho phép atom tại 0.
2. Bằng chứng cục bộ không thể xác thực lịch sử review từ archive equality.
3. Một số full text bị chặn hoặc thiếu abstract.
4. Provenance triển khai cần holdout hoặc deployment-label data mới.

Các blocker này không giải quyết được bằng cách chạy lại cùng mã nguồn và dữ liệu. Vì vậy báo cáo không gọi toàn paper là verified và không tự sửa manuscript.

## Ghi chú chạy

Một lần chạy `revisions/R14/grade.py` được khởi động lại. Nó hoàn tất clean build nhưng phần mutation builds kéo dài không phát thêm output và đã dừng thủ công. Kết quả đó không được dùng để nâng trạng thái. Các bằng chứng R14 đã có trước đó vẫn giữ nguyên.
