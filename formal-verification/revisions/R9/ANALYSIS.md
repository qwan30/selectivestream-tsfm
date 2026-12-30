# C056 · Hình dạng của loss Gaussian

Với s>0 cố định, đặt L(r)=E|r+sN| và k=1/√(2πs²). [Mục tiêu](Local.lean) và [proof](LocalProof.lean) tách hai mệnh đề.

**Gần 0.** Đối xứng cho L(r)=L(−r). Theo phép ghép ở [R6](../R6/Full.lean), L(r)−L(0) là kỳ vọng của max(|r|−|sN|,0). Khi |r|≤6, tam giác có diện tích r² và mật độ trên miền tam giác nằm giữa k exp(−r²/(2s²)) và k. Do đó k r² exp(−r²/(2s²)) ≤ L(r)−L(0) ≤ k r².
Chia cho r² khi r khác 0, hai cận cùng tiến tới k. Kết quả áp dụng từ cả hai phía. Không áp dụng cho s=0.

**Khi |r| lớn.** Cùng phép ghép cho L(r)−|r|=E max(|sN|−|r|,0). Hàm dưới kỳ vọng tiến về 0 và bị chặn bởi |sN| khả tích. Hội tụ bị chặn cho sai số tuyệt đối tiến về 0 mà không giới hạn |r| ở 6. Ở đây dùng loss chưa trừ mức nhiễu nền. Nếu trừ L(0), giới hạn của hiệu với |r| sẽ là −L(0).

Chỉ xét hình dạng loss trong manuscript.tex dòng 32. Thứ tự hai chính sách thuộc C005. Chứng chỉ không xác nhận ước lượng thực nghiệm mới.

