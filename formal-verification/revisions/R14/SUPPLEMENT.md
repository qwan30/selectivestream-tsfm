# R14 · Kiểm tra tay các lập luận bổ trợ

Phạm vi là crossing.tex, đoạn về chính sách tối ưu. Các công thức dưới đây giải thích lập luận trong bài. Không gán thêm khai báo Lean cho chúng.

## Hệ số và nghiệm

Cố định s>0. Viết H(r)=2Φ(r/s)−1 và Fₐ(r)=r+aH(r). Vì H′(r)=2φ(r/s)/s>0, Fₐ là song ánh tăng từ ℝ lên ℝ với mọi a≥0. Tính toàn ánh theo giới hạn ở hai đầu do |H|≤1. Nghiệm rₐ của Fₐ(r)=m cho dₐ=m−rₐ. Với a>0, đạo hàm theo d của kỳ vọng |m−d+sN| cộng d²/(2a) là d/a−H(m−d). Đạo hàm này tăng nghiêm và bằng 0 tại dₐ. Được đổi đạo hàm với kỳ vọng bởi thương sai phân trị tuyệt đối bị chặn bởi 1 và điểm gãy có xác suất 0.

Nếu m>0 và b>a≥0 thì rₐ>0 và Fᵦ(rₐ)=m+(b−a)H(rₐ)>m. Vì vậy rᵦ<rₐ và dᵦ>dₐ≥0. Với m=0, hành động luôn bằng 0. Do P(M>0)>0, lấy kỳ vọng bình phương vẫn tăng nghiêm. Tính liên tục theo a suy từ |dₐ−dᵦ|≤|a−b|, vì độ dốc Fₐ ít nhất 1 và |H|≤1. Khi a→∞, với ε>0 bất kỳ thì Fₐ(ε)>m từ một lúc nào đó, nên rₐ→0. Do 0≤dₐ≤M≤6, kỳ vọng bình phương liên tục từ 0 đến giới hạn E M². Ngân sách nằm nghiêm giữa hai mức này, nên hệ số tồn tại duy nhất.

## Hình dạng

Với a>0, đạo hàm của hàm ngược cho r′=1/(1+w) và d′=w/(1+w) với w=2aφ(r/s)/s. Khi m tăng trên nửa trục dương, r tăng nghiêm và φ(r/s) giảm nghiêm. Do đó d′ giảm nghiêm. Với m>0 có d<a vì H(r)<1 và d<m d′(0) vì d(0)=0 và độ dốc giảm. Tại 0, tiếp tuyến bằng giá trị hàm.

## Sai số đều

Với r≥0, phần tăng của loss so với r=0 là tích phân từ 0 đến r của H(t). Thế H(t)=2∫₀^(t/s) φ(u)du. Sai số giữa φ(0)r² và s nhân phần tăng đó không âm, bị chặn bởi

    2s φ(0) ∫₀ʳ ∫₀^(t/s) u²/2 du dt = φ(0)r⁴/(12s²).

Dùng 0≤1−exp(−u²/2)≤u²/2. Tính chẵn cho cùng kết quả khi r<0. Đây là một cận tay mạnh hơn cận đủ dùng trong Lean. Với L=αM và E d²=E L², khai triển hai bình phương cho α E[(M−d)²−(M−L)²]=E(d−L)². Không ngoại suy cho r tùy ý phụ thuộc s khi không có chặn đều. Không có kết quả mới về độ chính xác của hình minh họa.
