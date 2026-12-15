# Kiểm tra bổ sung bản TMLR v6

Ngày 12/12/2026 · [PDF đã kiểm tra](../first-return-v6/paper/manuscript.pdf) · [Review toàn văn](../REVIEW-TMLR-v6.md) · [Đối chiếu trích dẫn](citation_crosscheck_2026-12-12.xlsx) · [Biên bản kiểm tra](verification-v6-followup.json)

**Đề xuất giữ v6 để tác giả duyệt trước khi nộp.** Tôi nghiêng về chấp nhận trong phạm vi mô phỏng. Không phát hiện thêm lỗi P0 hay P1. Rủi ro phản biện lớn nhất là mức độ hữu ích khi tín hiệu báo trước, dạng sóng hoặc phân phối tải thay đổi. Chưa nộp bài. Không sửa các gói v6.

## Vì sao chưa cần thêm cặp giữ kín

Trên 65.536 cặp liên tục, lấy clipping trừ quy tắc hai mức đã hiệu chuẩn. Chênh lệch MAE của ABA là −0,028537 với khoảng 95% [−0,029135, −0,027939]. MAE giảm từ 0,270372 xuống 0,241835, tương ứng 10,55%. Với ABC, chênh lệch là −0,000548. Khoảng 90% [−0,001153, +0,000058] nằm trong biên ±0,005, cách biên gần nhất 0,003847. TOST cho p = 5,92 × 10⁻³⁴. Khoảng chứa 0 nên chưa có bằng chứng rằng clipping giảm lỗi ABC. Hai cận trên 95% của chi phí ABC so với dự báo neo lần lượt là 0,038156 và 0,038798, đều dưới 0,05.

Phân rã mô tả sau khi xem kết quả, tính từ [số liệu gốc, ô 85](replay/results/resolution/metrics.json). Mỗi đóng góp bằng tỷ trọng thành viên nhân với chênh lệch MAE trung bình trong nhóm. Phép cộng khôi phục từng chênh lệch chung với sai số dưới 10⁻¹⁴. Đơn vị suy luận chính vẫn là cặp.

| Theo bước clipping | Tỷ trọng | Đóng góp vào ΔABA | Đóng góp vào ΔABC | Chi phí ABC của clipping so với neo |
|---|---:|---:|---:|---:|
| Dưới trần | 53,93% | −0,034905 | +0,000577 | 0,018030 |
| Chạm trần | 46,07% | +0,006368 | −0,001125 | 0,058124 |
| Chung | 100% | −0,028537 | −0,000548 | 0,036502 |

Toàn bộ lợi ích ABA ròng đến từ nhóm dưới trần. Trong nhóm chạm trần, clipping có lỗi ABA cao hơn quy tắc hai mức. Chi phí ABC của clipping ở đó cũng cao hơn 0,05, dù thấp hơn mức 0,060566 của quy tắc hai mức. Ngân sách đã khóa áp dụng cho trung bình chung. Không có kiểm định xác nhận riêng cho nhóm.

Ở hỗn hợp 75% tải lớn, chi phí ABC của clipping là 0,051513 với khoảng 95% [0,048445, 0,054581]. Dữ liệu chưa xác nhận tuân thủ ngân sách và khoảng vẫn chứa 0,05. Khi tải mới đều trên [−4, 4], toàn bộ khoảng [0,051046, 0,055951] vượt 0,05. Đây là hai phép thử độ nhạy. Tăng số cặp cùng phân phối chính sẽ không giải quyết rủi ro thay đổi phân phối, độ nhạy với lần hiệu chuẩn hoặc tính hữu ích ngoài thực tế.

## Kiểm tra khả năng tái lập

Đã giải nén [ZIP bổ sung](../selectivestream-first-return-v6-tmlr.zip) vào thư mục mới. Dùng hai môi trường Python 3.12.10 sẵn có khớp các phiên bản trong [REPLAY](replay/REPLAY.md). Chưa thử cài môi trường từ đầu. Không chạy lại huấn luyện GPU và không lấy thêm mẫu.

| Hạng mục | Kết quả |
|---|---|
| Chấm lại các nghiên cứu trước | Kiểm thử fallback, hoán đổi đầu ra và oracle đạt. Đã chạy amplitude, matched-budget và hai lần sign 16.384 và 65.536 cặp. |
| Nghiên cứu v6 | Đã chạy prepare, replay và audit_resolution. Cả 7 ô, tổng cộng 294.912 cặp đánh giá, đều khớp. |
| Suy luận CPU lịch sử | Qua 256 kiểm tra can thiệp và 5 checkpoint với truy cập tương lai bị chặn. Tái tạo 11.776 dòng dự báo và kết quả hiệu chuẩn. [Dự báo](predict.log) · [Hiệu chuẩn](calibrate.log) |
| Dựng tài liệu | Dựng lại bảng, hình và PDF 13 trang. Cả 233 tệp khớp SHA-256, gồm 91 tệp liên kết với biên bản phân tích. Cả 18 tệp trong ZIP LaTeX khớp. |
| Phụ lục D | Chạy lại mã kiểm tra sáu tệp từ [phiên bản BizITObs đã khóa](https://github.com/BizITObs/BizITObservabilityData/blob/fec39821ee492aa4874e562d03695ce2e64a39a1/Complete/README.md). [Kết quả](field.json) khớp metadata lưu trữ. |

Lần đầu hiệu chuẩn amplitude thiếu bộ nhớ trong phép tính phân vị bootstrap. Chạy lại riêng từng lệnh trên CPU với ONEDNN_PRIMITIVE_CACHE_CAPACITY và DNNL_PRIMITIVE_CACHE_CAPACITY cùng bằng 2 đã thành công. Không đổi dữ liệu, mã, ngưỡng hay số lần bootstrap. Pandas cảnh báo về tham số float_precision và Tectonic báo thiếu cấu hình Fontconfig. Đầu ra vẫn khớp từng byte.

Con số 91 trong phụ lục D đến từ [quy tắc chia cửa sổ](../../scripts/build_gold.py) lấy 96 quan sát và 1 đích, bước nhảy 97 trên 8.834 dòng. Kiểm tra mã băm của hai bảng thành viên và nguồn gốc theo [manifest](../../manifests/prepared.json) cho 91 mã riêng thuộc một deployment. Không có sự kiện trả về đủ nhãn. Không mở các đích giữ kín của thiết kế cũ để đếm cửa sổ.

## Kiểm tra tài liệu tham khảo

13 khóa được dùng, 13 mục trong thư mục và 13 URL PDF khớp. Kết luận thủ công là **12 MATCH, 1 MINOR**. Không phát hiện sai danh tính, thứ tự tác giả, năm hay định danh bài. Các trang chặn đọc tự động được đối chiếu bằng hồ sơ Crossref, trang hội nghị, bản tác giả hoặc kho của trường. [Bảng quyết định và URL](decisions.json) ghi rõ nguồn và giới hạn từng phát biểu.

* [AutoMixer trên IBM Research](https://research.ibm.com/publications/automixer-for-improved-multivariate-time-series-forecasting-on-business-and-it-observability-data) và [bản tác giả](https://arxiv.org/abs/2310.20280) dùng Pankaj Dayama. V6 ghi P. S. Dayama. Tùy chọn dùng P. Dayama trong lần biên tập tiếp theo để khớp cách in.
* [Bản PDF của Blot và cộng sự](https://raw.githubusercontent.com/mlresearch/v258/main/assets/blot25a/blot25a.pdf) ghi Michael I. Jordan, nên giữ chữ I. [CEP v3](https://arxiv.org/abs/2506.14790v3) có năm tác giả và ngày sửa năm 2026. [aLTT](https://proceedings.mlr.press/v267/zecchin25a.html) xác nhận đúng thứ tự Zecchin, Park, Simeone.
* [Lakens](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/) hỗ trợ phương pháp TOST. Biên thực tiễn ±0,005 là lựa chọn của nghiên cứu. Tương tự, việc chọn 91 cửa sổ thuộc thiết kế nội bộ.

Các mục LaTeX viết tay được lưu nguyên văn trong [A](cx_A_ourbib.json) và chuyển sang BibTeX để so sánh với [B](cx_B_web.json). [Sai khác theo trường](cx_C_fielddiff.json) và [kết quả kiểm tra tự động](cx_gate.json) được lưu riêng. Hai lượt trích xuất không cách ly ngữ cảnh. Bộ kiểm tra chuyển cả 13 mục sang đối chiếu thủ công. Đây là kiểm tra có nguồn truy vết, không phải chứng nhận mù đôi.

## Phán quyết theo tiêu chí TMLR

Theo [tiêu chí chấp nhận](https://jmlr.org/tmlr/acceptance-criteria.html), bằng chứng đủ cho câu hỏi hẹp về độ phân giải của hiệu chỉnh trước phản hồi. Giá trị với người nghiên cứu dự báo là chỉ ra khi nào hai mức đã đủ và nhóm nào chịu chi phí. Nên giữ rõ ba giới hạn trong phản hồi reviewer gồm lý thuyết oracle, suy luận có điều kiện theo một lần hiệu chuẩn và thiếu dữ liệu triển khai đủ nhãn. [Hướng dẫn tác giả](https://jmlr.org/tmlr/author-guide.html) quy định gói bổ sung ẩn danh tối đa 100 MB. ZIP hiện có 68.236.463 byte. [Chính sách biên tập](https://jmlr.org/tmlr/editorial-policies.html) đặt trách nhiệm cuối cùng về nội dung và tính liêm chính ở tác giả.
