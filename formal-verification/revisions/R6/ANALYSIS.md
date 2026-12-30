# C005 · Chứng minh thay thế trong Lean

Nguồn là crossing.tex dòng 3–29 của release/first-return-v9. [Mục tiêu bất biến](../../extension/Crossing.lean) và [kiểm tra kiểu](../v9r27/FullAudit.lean) được khóa trước khi viết [Proof.full](Full.lean).

1. Áp dụng C066. Khi không binding, hai hành động bằng nhau hầu chắc chắn, slope bằng 1 và MAE bằng nhau với mọi s≥0. Khi binding, hai phần dư X=M−aM, Y=M−min(M,c) nằm trong [0,6] hầu chắc chắn, cùng năng lượng hành động, Δ(0)>0 và E X² < E Y². Δ là MAE tuyến tính trừ MAE cắt.
2. Đặt H(X,u)=E max(X−|u|,0), J(u)=H(X,u)−H(Y,u). Ghép N với −N trong luật chuẩn và dùng Fubini cho Δ(s)=E J(sN). Tính khả tích của N lấy từ hàm sinh moment. Hai hàm dưới kỳ vọng H bị chặn bởi 6. Hội tụ bị chặn cho liên tục, kể cả tại 0. Do đó J(0)=Δ(0)>0.
3. Diện tích tam giác trên [−6,6] là X². Fubini cho ∫J=E X²−E Y²<0. Với s>0, ảnh của sN có phương sai s². J triệt tiêu ngoài đoạn trên. Do đó Δ(s)=T(s)/√(2πs²), trong đó T(s)=∫J(u) exp(−u²/(2s²))du trên đoạn đối xứng. Hai nửa bằng nhau, khớp hệ số của bài. Dọc các số nguyên dương n→∞, T(n) tiến đến ∫J bởi hội tụ bị chặn. Suy ra tồn tại b>0 có Δ(b)<0.
4. Đặt t=(1−a)c/a. Bổ đề shape ở R5 so sánh hai phần dương theo từng M. Tích phân cho J giảm yếu theo bán kính đến t, rồi không dương. Chọn d∈(0,t] có J(d)=0 bằng định lý giá trị trung gian. Dấu hai phía yếu, nên vẫn áp dụng cho nguyên tử và cả đoạn bằng 0.
5. Với 0<s<b, tỉ số trọng số tại b và s tăng nghiêm theo |u|. Lấy k là tỉ số tại d. So sánh từng điểm cho T(b)<kT(s). Bất đẳng thức nghiêm ở u=0 vì J(0)>0 và d>0, rồi liên tục cho bất đẳng thức tích phân nghiêm. Do đó Δ(s)≤0 kéo theo Δ(b)<0. Bổ đề root kết hợp liên tục, hai dấu đầu cuối và phép truyền dấu để cho đúng một nghiệm dương cùng thứ tự nghiêm hai phía.

Phân loại ALTERNATIVE_PROOF. Bước ghép đối xứng thay cho đạo hàm và hàm sống trong bài. Chứng chỉ không đánh giá từng dòng phép đạo hàm gốc. Không dùng 1.593 lần quét làm tiền đề.
