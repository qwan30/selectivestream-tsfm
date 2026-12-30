# Lịch sử R5 và ranh giới chấp nhận

Đối tượng là release/first-return-v9 trên checkout 181856b9de645a64c0087b16d6b01f47c813e685. Cây v9 và formal-verification chưa được Git theo dõi, nên dùng hash nội dung. Không chỉnh sửa manuscript, protocol, đầu vào, kết quả cũ hoặc khóa cũ. Không gửi bản thảo ra ngoài. Các truy vấn nguồn mở chỉ dùng URL tham khảo công khai.

|Kiểm tra|Bằng chứng và quyết định|
|---|---|
|Chốt trước proof|A và B ghi nhận độc lập A0/B0, xét C005, C040, C050, sau đó xét bốn bổ đề. Xem A/A1.md, B/prefreeze.md, A/shift.md, B/shift-prefreeze.md, A/steps.md, B/steps-prefreeze.md. SPEC_LOCK và PARTIAL_LOCK khóa riêng phần này.|
|Đối chiếu|A/cross.md và B/cross.md. Hai reviewer xác nhận phản ví dụ, giới hạn suy luận và phân biệt brentq với bisection.|
|Sửa chung lần 5|StepsProof_R5.lean chỉ thêm phép khử mẫu dương cho ratio. grade_R5.py chặn tối ưu hóa, ghim các proof và kiểm tra Steps. regression_R5.py dùng cận hữu tỉ cho C035. B/statistics_R5.py sửa phân vị t. Tất cả tệp cũ vẫn ở nguyên vị trí.|
|Chấm lại|R5.log exit 0 SHA-256 07526ff8a9ba028b3397b8348f5e35a6cfb7337e5b073d0b751a86d0fc525e90. B/R5-grade.log exit 0 SHA-256 f2d88964b3a298274727bc1553bd116b048aa1cab78efa3f0445a03cc98c945d. So sánh 15 tên và kiểu, tập axiom, hash và đối chứng thay vì so toàn log có ký tự tiến độ hiển thị khác nhau.|
|Đối chứng|Đổi u<v thành u≤v, đổi 0<m thành 0≤m, cho phép x=0 trong định nghĩa support dương, thay đích audit bằng True đều bị chặn do hash. Thử admission và axiom giả chỉ trong bản sao hủy sau kiểm tra. Lean in ra phụ thuộc tương ứng và grader từ chối cả hai.|
|Giới hạn|Axiom cho phép là propext, Classical.choice, Quot.sound. Không có comparator hoạt động. Hash trên cùng máy là kiểm tra tính nhất quán với digest đã giữ, không phải rào chắn truy cập. Không dùng log có lỗi làm bằng chứng chấp nhận.|
