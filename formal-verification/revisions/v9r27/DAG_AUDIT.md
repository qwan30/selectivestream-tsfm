# Kiểm tra các nghĩa vụ theo phụ thuộc

Đây là lập luận trên giấy cho những dòng toán học còn lại. Mỗi mục nêu phần cần triển khai bằng Lean. Bản ghi không thay đổi các Prop đã khóa. Xem ANALYSIS.md cho C005 và C006.

## C031 → C001 → C002, C061

Với W>0, |d|≤W, tách tích phân |u−d| tại d cho ((W+d)²+(W−d)²)/2. Trừ W² rồi chia 2W được d²/(2W). Tính độc lập cho phép tích phân theo luật đều trước. Hiệu hai loss bị chặn tuyệt đối bởi |D|, nên phép trừ trong tích phân hợp lệ kể cả khi E|A| chưa biết hữu hạn. Theo tam giác và không âm của phương sai |D|, G≤E|D|≤√E[D²]≤√(2Wh). Khi W=6 và 0≤h≤1/3, đặt k=√(12h)≤2. D bằng k theo dấu A không vượt đích, đạt cả hai đẳng thức, kể cả k=0 và 2. Dạng tổng quát muốn đạt cần k≤W và k≤a_min. C031 chỉ chứng nhận đại số sau bước tích phân.

Với M độc lập dấu S và bộ sinh ngẫu nhiên riêng độc lập cả cặp, M độc lập (S,randomness) và do đó độc lập D·S. Có thể lấy kỳ vọng C026 theo luật hành động này. Giá trị √0.6 thuộc [0.1,2] và tốn 0.05. Khi biết M, hai bước 0.1 và √1.19 không vượt đích, có moment bậc hai 0.6, gain 0.5954356057. C039 với c=√1.19 cho tối ưu trên [0,6] sau phản xạ và cắt bỏ vượt đích. Chưa có proof Lean về luật tích, tích phân đều hay chuyên biệt hóa tối ưu.

## C003, C042 → C004, C063

Với CDF liên tục đối xứng, thương sai phân bị chặn bởi 1 và điểm gãy có xác suất 0. Đạo hàm φ′(d)=2F(d)−1 không giảm, bằng 0 tại 0. Hàm φ chẵn, 1-Lipschitz, tăng yếu trên nửa dương, φ(d)≥d−2E|U| nên tập zero ở nửa dương là đoạn đóng hữu hạn [0,z]. Phản xạ đúng dấu và cắt tại M cùng giới hạn hành động chỉ giảm loss và chi phí. Khi trần nhỏ hơn đích, hiệu gain của hai hành động không vượt trần vẫn là hiệu hành động. Hàm c↦Eφ(min(M,c)) liên tục, tiến tới chi phí đầy đủ theo hội tụ bị chặn bởi M. Với 0<h<chi phí đầy đủ, IVT cho c>z và φ′(c)>0 theo tính lồi. Từng min(M,c) tối đa hóa d−φ(d)/φ′(c) trên [0,M]. Tích phân và tính khả thi cho tối ưu. Ở h=0 mọi hành động khả thi có giá bằng 0 hầu chắc chắn nên chọn min(M,z). Khi đủ ngân sách, chọn M, kể cả chi phí đầy đủ bằng 0. Chưa có Lean về đạo hàm, endpoint và tích phân tối ưu.

Tại mỗi prefix với luật điều kiện khả tích, dưới vi phân của loss ở d là [2F(d−)−1,2F(d)−1] bằng giới hạn trái/phải của thương sai phân. Cộng λφ′(d) và nón pháp tuyến của miền hành động. Điều kiện chứa 0 cho phương trình khi khả vi nội điểm, điều kiện một phía ở biên và median chiếu vào miền khi λ=0. Với C063, áp dụng cho T ở từng bin hoặc gần khắp |x|. R=±1 hầu chắc chắn và Z đối xứng độc lập của đặc trưng trong mô hình restricted hoặc known. Với nghiệm đo được và λ≥0 chung thỏa bù trừ, lấy kỳ vọng bất đẳng thức phạt rồi dùng ngân sách đối thủ. Không cần coi λ là xác suất. Chưa formalize kernel điều kiện, lựa chọn đo được, biên và bù trừ. Draft C004 chỉ có phương trình nội điểm.

## C039, C066 → C007, C056

Với s>0, đặt H(r)=2Φ(r/s)−1. Phương trình d−aH(m−d)=0 có vế trái liên tục tăng nghiêm, giá trị trái dấu ở 0 và m nếu m>0, nghiệm 0 nếu m=0. Nghiệm liên tục theo (a,m) do tính đơn điệu nghiêm và compact của [0,6]. Khi m>0 nghiệm tăng nghiêm theo a, đi từ 0 đến m (chia phương trình cho a ở vô cực). Kỳ vọng bình phương liên tục tăng nghiêm theo hội tụ bị chặn và P(M>0)>0, nên tồn tại duy nhất a khớp Q. Điều này cũng cho chính sách đo được. Phạt d²/(2a) làm mục tiêu lồi nghiêm cả trên miền có dấu. Lấy kỳ vọng và trừ chi phí cho tối ưu duy nhất hầu chắc chắn. Vi phân ẩn cho d′=w/(1+w) trong (0,1). Phần dư tăng nghiêm làm w giảm nghiêm với m>0. Tính lõm nghiêm và d(0)=0 loại trừ đường thẳng qua hai điểm support dương. Với clip, nếu có điểm dương ≤c thì d<m ở đó, còn nếu cả hai điểm >c thì clip bằng nhau nhưng d tăng nghiêm. Liên tục chuyển bất đẳng thức tại điểm support thành bất đẳng thức với xác suất dương.

Sai số đồng đều khi s↓0 không quá sE|N|, nên C039 cho E(dₛ−C)²≤4csE|N|. Với ℓₛ(r)=E|r+sN|, ℓₛ′′(r)=2φ₀(r/s)/s, φ₀ là mật độ chuẩn. Do 0≤1−exp(−u)≤u với u≥0, tích phân hai lần cho
0≤φ₀(0)r²−s(ℓₛ(r)−ℓₛ(0))≤φ₀(0)r⁴/(12s²).
Đây cũng là dạng định lượng của C056 tại s cố định. Khi |r| lớn, 0≤ℓₛ(r)−|r|≤2sφ₀(|r|/s) từ công thức chuẩn gấp. Với E d²=E L² và L=aM, khai triển cho E[(M−d)²−(M−L)²]=E(d−L)²/a. Dùng cận trên với dₛ, cận dưới với L và tối ưu được E(dₛ−L)²≤108a/s². Chưa có chứng chỉ Lean cho phương trình, các đạo hàm và giới hạn.

## C005, C027 → C014 và C043

Ghép hai thế giới bằng cùng lịch sử, cue, nhãn novel, các biến ngẫu nhiên của learner và cùng số mẫu. Chỉ s trong nhánh return thay đổi, nên phép chiếu sang dữ liệu quan sát là cùng một hàm trên không gian ghép. Mọi selector giữa đúng hai policy có cùng xác suất q chọn clip. Hai regret là (1−q)g₋ và qg₊, do đó C027 cho cận dương, đạt khi q=g₋/(g₋+g₊). Không suy ra cận cho learner được chọn policy thứ ba. Phần nhận dạng riêng cần luật prefix giống nhau, cùng kernel kết quả theo nhánh, và dự báo không tác động kết quả. Tích phân theo kernel rồi prefix cho cùng trung bình. Khi đổi hỗn hợp phải có overlap và điều chỉnh xác đáng. Draft giả sử P=Q, chưa dựng phép ghép trong Lean.

## C028, C029, C039 → C015

Trên [0,c], sắp các mức phân biệt rồi cắt tại trung điểm hai mức liên tiếp, giao với đoạn và thêm ô rỗng. Khoảng cách gần nhất không lớn hơn khoảng cách tới lựa chọn ngẫu nhiên ở từng mẫu. Trên đoạn độ dài u, sai số bình phương tích phân nhỏ nhất u³/12 và trị tuyệt đối nhỏ nhất u²/4, cùng đạt tại trung điểm. Jensen cho tổng u³≥c³/K², dẫn tới c²/(24LK²) sau chia 2cL. Trên [0,c/2], C029 cùng tổng u²≥c²/(4K) cho c²/(32LK) sau chia 8L. Ngoài đoạn tương ứng dùng không âm của chênh lệch phạt. Cả hai cận dưới gồm K=1. Khi K≥2 đặt δ=c/(K−1), lấy δ⌊min(M,c)/δ⌋. Hàm đo được, có tối đa K mức, không tăng giá và mất tối đa δ. Chưa có Lean cho tích phân ô, hình học, Jensen hữu hạn và phép dựng lưới.

## C040, C044, C050, C052, C060

C040 chỉ xét M∈{0,m} hầu chắc chắn với m dương có khối lượng dương. Đây là cách viết tương đương của một điểm support dương trên ℝ vì phần ngoài support được phủ bởi họ đếm được các khoảng hữu tỉ độ đo 0. C050 áp dụng cho hai quy tắc chính bằng g(p,x)=px hoặc sign(x)min(|x|,p). Tham số chỉ phụ thuộc mảng (y−b,u−b) theo trial/run.py. Hai mảng trùng nhau cả khi đổi gốc. Mở rộng hàm fit tùy ý ngoài miền thành công không chứng minh tồn tại nghiệm. Không khẳng định số chấm động bất biến từng bit.

C044 đặt E=b−8, V=ξ−2E, q²=σξ²+4v_E. Hai biến Gaussian E+2v_E V/q² và V có hiệp phương sai 0 nên độc lập. Phương sai biến thứ nhất v_E−4v_E²/q² cho kernel Gaussian có trung bình −2v_E z/q tại V=qz. Đây là phiên bản điều kiện, không chia cho xác suất điểm. C052 với 0≤p<1 và các loss hữu hạn, hiệu mục tiêu hỗn hợp của hai quy tắc là (1−p) nhân hiệu R+pH/(1−p), do baseline triệt tiêu. Bảo toàn cả hòa và trường hợp p=0. C032 mới chứng minh phần đại số. C060 với K′ bội của K thì mỗi cut cũ nằm trong lưới mới, kể cả quy ước ô cuối kéo tới vô cực. Lặp hành động cũ trên từng ô con bảo toàn rủi ro và giá, suy ra infimum không tăng. Chưa có chứng chỉ Lean về luật Gaussian điều kiện, công thức hỗn hợp từ luật nhánh hay ánh xạ phân hoạch.
