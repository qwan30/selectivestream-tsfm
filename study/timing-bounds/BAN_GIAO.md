# Bàn giao nghiên cứu sai số RUM của FeMux

**Dừng phát triển bộ quy tắc mới tại mốc dev.** Với cùng giới hạn 20 giây cho mỗi phương pháp trên mỗi ca, bộ quy tắc kết hợp SMT và bộ giải SMT theo thứ tự sự kiện đưa ra cùng kết luận ở cả 32 ca tổng hợp. Mỗi phương pháp giải được 31 ca. Mức tăng độ phủ bằng 0 điểm phần trăm, dưới ngưỡng 15 điểm đã đăng ký. Với chỉ một ca còn lại, ngay cả khi giải được cả 32 ca, mức tăng trên bộ dev này cũng chỉ là 3,125 điểm. Bộ 192 ca mới chưa được chấm. Các tập xác nhận Azure và IBM vẫn đóng. [Báo cáo tiếng Anh](technical-report.pdf) · [Giao thức](registration.md) · [Quyết định dev](dev/decision.json)

## Cách dựng lịch ảnh hưởng đến điều gì?

Pilot Azure 2021 trước đây có hai cửa sổ sáu giờ, tổng cộng 45.366 lượt gọi từ 42 ứng dụng. Ở mỗi thời gian khởi động 808 ms và 5.000 ms, số lần đảo hạng tổng hợp giữa FeMux và chính sách phân vị 60 phút là **0/4** khi thay lịch suy ra bằng hai lịch thay thế. Giá trị tuyệt đối vẫn nhạy với lịch. Ở ngày 2 với khởi động 808 ms, chi phí FeMux tăng từ 7.031,75 RUM theo lịch suy ra lên 18.609,32 khi các request đến đồng thời. Trên mẫu B2 Azure 2019 riêng gồm 12 ứng dụng, chính sách phân vị tốn hơn FeMux 14,86%. [Chỉ mục kết quả cũ](legacy-index.md) · [Bảng chi phí Azure 2021](evidence/d02/femux-pilot/run-001/totals.tsv)

Phản ví dụ do AI đề xuất cho thấy đảo hạng vẫn có thể xảy ra. Với một request dài một giây và cùng hành động của hai chính sách, đặt request ở giây 1 giúp chính sách phân vị thắng 0,196103 RUM. Chuyển nó sang giây 30 tiết kiệm cho FeMux 29 pod-giây nhàn rỗi và FeMux thắng 0,094799 RUM. Ví dụ này chứng minh khả năng đảo hạng trong mô phỏng. Hai cửa sổ dev chưa đủ để ước lượng tần suất ngoài thực tế. [Lịch và chi phí chính xác](evidence/d02/femux-pilot/witness.json)

## Kết quả mới trên CPU

Nghiên cứu mới cố định một chuỗi hành động, số request và thứ tự thời lượng phục vụ trong từng phút. Đại lượng E là sai lệch RUM tuyệt đối lớn nhất so với lịch rải đều. Mức dung sai là 10% của giá trị lớn hơn giữa RUM tham chiếu và 1 RUM. Một lịch cụ thể có thể chứng minh vượt ngưỡng. Kết luận trong ngưỡng đòi hỏi cận đúng cho mọi lịch hợp lệ.

- Oracle độc lập đối chiếu 124.025 lịch trên chín ca. Hai ca một request vét đủ 60.000 vị trí mili-giây mỗi ca. Bảy ca còn lại vét hết lưới đã ghi cho từng ca. Giữ sẵn một pod với request 1 ms cho E = 0. Cấp pod theo nhu cầu cho request 1.000 ms cho E ≈ 0,3009 RUM, vượt ngưỡng trên RUM tham chiếu ≈ 1,0989. [Cực trị và lịch đạt cận](pilot/oracle-results.json)
- Kiểm bổ sung bao phủ bảy nhánh quy tắc, 150 ca và 6.300 lịch. Chín trong mười truy vấn SMT độc lập xác minh được cận trên trong ngân sách kiểm. Một truy vấn hết giờ. [Biên nhận kiểm chứng](pilot/certificate-audit.json) · [Lập luận về cận](proof.md)
- QuASI đã dùng bộ đếm thô và SMT để chặn các đại lượng của hàng đợi mạng. Đóng góp được thử ở đây là các quy tắc riêng cho chi phí replay FeMux. Trên dev, chúng chưa làm tăng số ca phân định được so với bộ giải theo thứ tự sự kiện. [Đối chiếu công trình gốc](novelty.md)

| Phương pháp trên 32 ca dev tổng hợp | Trong ngưỡng | Vượt ngưỡng | Chưa phân định |
|---|---:|---:|---:|
| Thử các lịch cố định và ngẫu nhiên | 0 | 24 | 8 |
| Vét cạn theo thứ tự | 3 | 24 | 5 |
| SMT theo thứ tự sự kiện | 6 | 25 | 1 |
| Quy tắc mới + cùng bộ SMT | 6 | 25 | 1 |

Ca chưa phân định là `change_drain_1_0`. Hai phương pháp SMT đều giải được 8/8 ca tải thưa, 8/8 ca tải đều, 8/8 ca tải dồn và 7/8 ca chuyển chế độ có công việc kéo qua cuối kỳ. [Từng lịch và kết luận](dev/dev.tsv) · [Độ rộng cận và thời gian theo nhóm tải](dev/interval-summary.tsv)

## Chi phí và tái lập

Lượt vét cạn mất 6,13 giây CPU. Lượt dev hoàn chỉnh mất 140,83 giây CPU, 144,96 giây thực và đạt đỉnh 60,79 MiB bộ nhớ tiến trình. Tệp kết quả dev của lượt này chiếm 34.422 byte. Lượt trước bị gián đoạn sau khi lưu 92/128 dòng. Lượt chạy lại dùng cùng bộ đầu vào và lặp lại đủ 92 kết luận. Bảng chính chỉ dùng lượt hoàn chỉnh. Máy thực hiện toàn bộ trên CPU cục bộ. [Biên nhận thực thi](execution-receipt.json) · [Hồ sơ oracle](pilot/oracle-profile.json)

Sau khi giải nén ZIP, chạy lệnh dưới đây trong thư mục chứa `reproduce.py`. Thay `repeat-full` bằng đường dẫn mới ở mỗi lần chạy. Lệnh kiểm mã băm, vét lại oracle, tính lại điểm cho từng lịch làm chứng và chạy lại cả bốn phương pháp. Cách chạy nhanh và cách dựng lại PDF có trong [README](README.md).

```powershell
uv run --no-project --python 3.12.10 --with-requirements requirements.txt -- python -B reproduce.py full repeat-full
```
