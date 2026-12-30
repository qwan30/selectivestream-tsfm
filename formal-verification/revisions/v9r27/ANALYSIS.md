# C005 và C006 · kiểm tra giải tích trên toàn miền

## C005 · chứng minh thay thế trên giấy

Nguồn crossing.tex 3–29, Candidate.C005. Ký hiệu C=min(M,c), L=aM với a bằng slope của paper. C066 xử lý nhánh không binding. Trên nhánh binding, C066 cho 0<a<1, E C²=E L², Δ(0)>0 và E X²<E Y², với X=M−L, Y=M−C và Δ=MAE(L)−MAE(C). X,Y đều thuộc [0,6] hầu chắc chắn. Dùng tích xác suất với N chuẩn độc lập, kể cả khi M chỉ đo được hầu khắp nơi, bằng cách chọn phiên bản đo được của M. Mọi MAE hữu hạn vì bị chặn bởi 6+|s||N| và E|N|=√(2/π).

1. Đặt J(u)=E[(X−u)₊−(Y−u)₊] cho u≥0. Với Z=X hay Y, (Z−u)₊ là tích phân chỉ báo Z>v trên [u,6] khi u≤6. Tonelli cho đúng J của paper, kể cả luật có nguyên tử. J liên tục do mỗi phần dương là 1-Lipschitz theo u. J(0)=Δ(0)>0, J=0 trên [6,∞). Tích phân mỗi phần dương trên [0,6] bằng Z²/2. Fubini cho ∫J=(E X²−E Y²)/2<0.
2. Đặt t=c(1−a)/a. Khi aM≤c, Y≤X≤t. Hiệu phần dương giảm yếu đến 0 rồi bằng 0. Khi aM≥c, t≤X≤Y. Hiệu không đổi trên [0,t], không dương sau t. Lấy kỳ vọng cho J giảm yếu trên [0,t] và không dương sau t. Do ∫J<0, có b∈(0,6) với J(b)<0. Nếu t≥b áp dụng IVT trên [0,b], nếu t<b áp dụng trên [0,t]. Có d∈(0,6) sao cho J≥0 bên trái và J≤0 bên phải. Không cần J có đúng một nghiệm.
3. Đối xứng N cho (|r+x|+|r−x|)/2−|x|=(r−|x|)₊ khi r≥0. Thế x=sN rồi lấy hiệu hai luật dư. Fubini hợp lệ vì hiệu phần dương bị chặn bởi 6. Suy ra Δ(s)=E J(s|N|) với s≥0. Với s>0, mật độ nửa chuẩn và đổi biến u=s|N| cho Δ(s)=√(2/π) I(s)/s, I(s)=∫₀⁶ J(u)wₛ(u)du, wₛ(u)=exp(−u²/(2s²)). Đổi thứ tự trên tam giác 0≤u≤v≤6 cho dạng ∫q(v)(2Φ(v/s)−1)dv. Đạo hàm theo r của E|r+sN| bằng 2Φ(r/s)−1 vì thương sai phân bị chặn bởi 1 và xác suất điểm gãy bằng 0. Cách ghép đối xứng không cần dùng đạo hàm ấy.
4. |Δ(s)−Δ(s′)|≤2E|N||s−s′| với mọi s,s′ thực, kể cả 0. Khi s→∞, wₛ→1, |Jwₛ|≤6 trên đoạn hữu hạn nên I(s)→∫J<0. Do đó tồn tại B>0 với Δ(B)<0. IVT cho nghiệm trong (0,B).
5. Khi 0<s<h, R(u)=wₕ(u)/wₛ(u)=exp((s⁻²−h⁻²)u²/2) tăng nghiêm trên [0,∞). Đặt k=R(d)>0. Hàm liên tục J(u)wₛ(u)(R(u)−k) không dương trên [0,6], âm tại 0 nên âm trên cả một khoảng có độ dài dương. Tích phân cho I(h)<kI(s). Do đó Δ(s)≤0 kéo theo Δ(h)<0. Tại nghiệm s*, mọi h>s* đều cho Δ(h)<0. Nếu có 0<s<s* với Δ(s)≤0 thì Δ(s*)<0, mâu thuẫn. Kết hợp Δ(0)>0 cho toàn bộ thứ tự và duy nhất.

Đây là chứng minh giải tích, không phải chứng chỉ Proof.full. Bốn mục tiêu Steps kiểm tra những đoạn cục bộ. Để nối tới Candidate.C005 vẫn phải formalize các kỳ vọng, Fubini, luật nửa chuẩn, cận liên tục, giới hạn và dấu tích phân nghiêm. Các phép quét không tham gia lập luận.

## C006 · miền mở rộng theo ủy quyền

Giữ nguyên ghi chú AMBIGUOUS_SPEC cho câu chữ ban đầu và draft mật độ toàn cục. Với quyền lựa chọn được trao trong thread, xét riêng luật đối xứng có moment tuyệt đối hữu hạn và hạn chế trên (0,6) tuyệt đối liên tục với mật độ dương không tăng. Cho phép p=P(U=0), nguyên tử ở ±6 và luật đuôi bất kỳ thỏa hai điều kiện đầu. Không cho phép phần kỳ dị trong (0,6).

Ghép U với −U cho φ(d)=E[(d−|U|)₊]=pd+2∫₀ᵈ(d−u)f(u)du trên [0,6]. Giá trị tại d=6 không nhận đóng góp của nguyên tử biên. Trên 0<v<36,
g′(v)=p/(2√v)+(1/√v)∫₀^√v f(u)du.
Hạng thứ hai không tăng vì là trung bình đầu đoạn của hàm không tăng. Hạng đầu không tăng, có thể phân kỳ khi v↓0. Vậy g tăng nghiêm và lõm trên đoạn đóng nhờ liên tục ở hai đầu. φ lồi nghiêm vì đạo hàm tăng nghiêm ở nội điểm. Không cần khả vi hai phía tại 6.

Đặt l=a²M², z=C². Nếu l<z≤c² thì độ dốc dây cung ít nhất g′(c²), nhân với l−z âm cho g(l)−g(z)≤g′(c²)(l−z). Nếu l>z thì z=c² và tiếp tuyến cho cùng cận. Lấy kỳ vọng triệt tiêu vế phải. Hàm b↦Eφ(bM) liên tục và tăng nghiêm trên [0,1] vì P(M>0)>0. Giá trị tại 1 vượt Eφ(C) do binding. Do đó có duy nhất β∈[a,1) khớp harm. Xβ=(1−β)M≤X nên bất đẳng thức moment nghiêm vẫn đúng.

Để kiểm tra thứ tự tại 0, lấy λ=1/φ′(c)>0. Hàm d−λφ(d) lõm nghiêm, tăng tới c rồi giảm, có cực đại duy nhất tại C trên [0,M]. βM và C khác nhau với xác suất dương, vì nếu bằng nhau thì M>0 buộc M=c/β, trái giả thiết hai giá trị dương trong support. Lấy kỳ vọng và triệt tiêu chi phí khớp cho E C>E βM. Áp dụng lại bước 1–5 với β. Kết luận này mở rộng lập luận tay. Công thức đạo hàm thiếu hạng p của paper không đúng nếu p>0. Không đổi Candidate.C006 và không đóng claim bằng bản mở rộng.
