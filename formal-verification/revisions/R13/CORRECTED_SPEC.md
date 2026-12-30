# C006 · Đề xuất làm rõ riêng

Giữ nguyên câu chữ và đặc tả đã khóa. Đề xuất diễn đạt áp dụng cho luật độc lập đối xứng có moment tuyệt đối hữu hạn, với hạn chế trên (0,6) tuyệt đối liên tục và có một đại diện mật độ dương không tăng. Cho phép nguyên tử ở 0, ±6 và bên ngoài. Giữ hệ số khớp chi phí trong [0,1].

Với p=P(U=0) và 0<v<36, sửa công thức thành

    g′(v) = p/(2√v) + (1/√v) ∫₀^√v f(u) du.

Vì g(v)=E[(√v−|U|)₊], thương sai phân theo d=√v bị chặn bởi 1 và không có nguyên tử ở ±d. Do đó đạo hàm theo d là P(|U|<d)=p+2∫₀ᵈ f(u)du. Chỉ cần đạo hàm trái tại v=36, không giả định đạo hàm hữu hạn ở 0. Nếu yêu cầu mật độ toàn cục, p=0 nên không cần hạng bổ sung. Câu về cận trên của miền cần giới hạn tới 36.

Ví dụ kiểm tra gồm 1/2 δ₀ cộng 1/2 Uniform[−6,6]. Khi đó g(v)=√v/2+v/24. Nếu thay một nửa phần đều bằng hai khối lượng bằng nhau tại ±6, g(v)=√v/2+v/48 trên [0,36]. Cả hai đều có hạng 1/(4√v) mà công thức cũ bỏ qua. Không suy ra kết luận đảo thứ tự sai.
