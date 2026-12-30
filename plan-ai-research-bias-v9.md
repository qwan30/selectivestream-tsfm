# Kế hoạch end-to-end nâng chất lượng paper bằng audit bias của quy trình AI

## 1. Mục tiêu và điểm xuất phát

Mục tiêu là tạo một bản paper tiếp theo có bằng chứng khoa học rõ hơn và có quy trình AI nghiên cứu độc lập hơn. Bản v8 hiện tại đã qua 11 vòng review–edit–review, được reviewer cuối đánh giá Ready, 7/10. Proof, bảng số liệu, protocol, replay và hash đã được kiểm tra. Không mở đầu bằng việc chạy thêm review để tìm một điểm số cao hơn.

Phạm vi nghiên cứu của bản hiện tại là mô hình vô hướng một chiều, dữ liệu mô phỏng, clipping và linear shrinkage dưới cùng một ngân sách harm. Bằng chứng thực địa chưa có event đủ điều kiện với nhãn return/novel độc lập.

## 2. Câu hỏi và tiêu chí hoàn thành

### Câu hỏi nghiên cứu

Trong mô hình đã khai báo, khi nào nhiễu ở nhánh return làm thay đổi thứ hạng giữa clipping và linear shrinkage dưới cùng ngân sách harm, và kết luận đó ổn định đến mức nào dưới các thay đổi đã định trước của phân phối, ngân sách và noise?

### Multi-Axis DoD

- **Functional** — mọi claim chính có định nghĩa, giả định, kết quả và trạng thái confirmatory hoặc exploratory.
- **Integration** — paper, mã, dữ liệu, PDF, ZIP và report dùng cùng một snapshot số liệu.
- **Invariants/Data** — split, seed, threshold, calibration set và held-out set không chồng lấn. Mọi file đầu vào có hash.
- **Security/Blindness** — manifest double-blind không chứa plaintext identity hoặc đường dẫn nội bộ.
- **Real-surface** — PDF dựng được, đọc được bằng text extraction và hình không bị lỗi bố cục.
- **Regression** — các phép kiểm tra v8 vẫn pass sau mọi thay đổi.

Thiếu bằng chứng cho một trục được ghi là `INCONCLUSIVE` và không được gọi là pass.

## 3. Những nguồn bias cần audit

1. **Model-family bias** — các vòng cuối dùng cùng dòng Gemini nên không phải là nhiều đánh giá độc lập.
2. **Writer–reviewer coupling** — cùng một workflow có thể viết, sửa và tổng hợp review.
3. **Score chasing** — điểm 7, 5 và 7 giữa các bản cho thấy điểm không phù hợp làm stopping rule.
4. **Anchoring** — reviewer sau có thể bị dẫn bởi framing và nhận xét của reviewer trước.
5. **Prompt and representation bias** — reviewer có thể chỉ thấy PDF và các phần trích xuất của ZIP.
6. **Post-hoc tuning** — hệ số `a=0.82` được chọn sau khi xem kết quả hậu nghiệm.
7. **Selective reporting** — thí nghiệm lịch sử bị chuyển khỏi PDF qua các vòng chỉnh sửa.
8. **Automation overtrust** — lời kết luận của AI có thể được chấp nhận mà chưa có phép tính độc lập.
9. **Scope inflation** — kết quả mô phỏng một chiều dễ bị diễn giải rộng hơn dữ liệu.
10. **Polish bias** — văn phong trôi chảy có thể che cho giả định chưa được kiểm tra.

## 4. Kế hoạch thực hiện

### Phase 0 — Khóa phạm vi và baseline

**Đầu ra**

- `study-contract.md` ghi câu hỏi falsifiable, null, baseline mạnh nhất, venue, page budget và phạm vi tổng quát hóa.
- `claim-evidence-matrix.tsv` liệt kê từng claim, assumption, artifact, inference type, limitation và trạng thái.
- `ai-research-audit.md` ghi model, phiên bản, prompt, tài liệu đã đọc, reviewer route, hash, chi phí và thời điểm.
- Snapshot hash của PDF v8, ZIP, analysis receipt, trial results và các nguồn LaTeX.

**Cổng kiểm tra**

- Không thay đổi raw output hoặc kết quả v8.
- Claim không có artifact hoặc assumption phải chuyển thành `INCONCLUSIVE`.
- Phân biệt rõ theorem, confirmatory experiment, exploratory analysis và future work.

### Phase 1 — Audit độc lập quy trình AI

Tạo bốn brief riêng, mỗi brief chỉ nhận bản ẩn danh và artifact đã hash.

1. Mathematical auditor kiểm tra proof và điều kiện áp dụng.
2. Statistical auditor kiểm tra sampling, CI, multiple comparisons, calibration và leakage.
3. Scope auditor kiểm tra claim vượt quá mô hình một chiều và dữ liệu mô phỏng.
4. AI-bias auditor kiểm tra model-family bias, anchoring, prompt bias, score chasing và writer–reviewer coupling.

**Thiết kế review**

- Ít nhất hai họ model khác nhau.
- Một reviewer hoàn toàn mới không được đọc các review trước.
- Không truyền score mục tiêu hoặc lời biện hộ của tác giả.
- Reviewer ghi lỗi có thể kiểm tra riêng với góp ý biên tập.
- Kết luận dựa trên issue-level agreement và bằng chứng, không dựa trên trung bình điểm.

**Đầu ra**

- `audit/01-math.md`
- `audit/02-statistics.md`
- `audit/03-scope.md`
- `audit/04-ai-bias.md`
- `audit/reviewer-agreement.tsv`

### Phase 2 — Sửa manuscript ở mức ít rủi ro

Thực hiện trước khi chạy thí nghiệm mới.

- Ghi `a=0.82` trong caption Bảng 3 và 4 là oracle-informed comparator.
- Giải thích sớm nguồn gốc của `Uniform[-6,6]`, `|A| >= 2` và `h=0.05`.
- Thêm hình so sánh clipping, linear shrinkage và `d_s(m)` ở nhiều mức noise.
- Nêu ngay mô hình vô hướng, dữ liệu mô phỏng và thiếu validation thực địa trong Abstract hoặc Introduction.
- Thêm bảng claim–assumption–evidence–status vào supplementary hoặc report.
- Rà soát title để không gợi phạm vi lớn hơn mô hình thực tế.

**Cổng kiểm tra**

- Biên dịch PDF.
- Kiểm tra page count, font size, `??`, missing references, overfull boxes và text extraction.
- Kiểm tra mọi số trong prose, table và figure lấy từ cùng canonical snapshot.

### Phase 3 — Confirmatory sensitivity study

Chỉ thực hiện sau khi protocol và seed đã khóa.

**Các yếu tố cần khóa trước**

- Phân phối tải mới.
- Mức harm budget.
- Gaussian và ít nhất một noise family khác.
- Các seed và số lần lặp.
- Clipping, linear shrinkage và adaptive rule.
- Primary endpoint, equivalence margin, multiplicity family và đơn vị suy luận.

**Quy tắc dữ liệu**

- Calibration và held-out disjoint.
- Không chọn threshold, slope hoặc cut trên held-out.
- Lưu lineage, seed ledger, raw outputs và freeze receipt.
- Phân tích sau khi mở held-out được gắn `exploratory_post_hoc`.

**Đầu ra**

- `study/lineage.tsv`
- `study/freeze.json`
- `study/protocol.md`
- `study/results.json`
- `study/audit.json`
- `study/analysis_receipt.json`
- `study/figures/`

### Phase 4 — Kiểm chứng và review vòng kín

Chạy theo thứ tự sau sau mỗi lần sửa.

1. `verify_freeze.py` kiểm tra lineage, pilot controls, seed và transitive code closure.
2. Chạy mã từ đầu trên môi trường sạch.
3. `verify_analysis.py --require-sections all` kiểm tra sampling, scorer invariance, operating points, gold audit và claim polarity.
4. Dựng PDF và ZIP từ canonical snapshot.
5. Chạy một fresh-session cross-vendor blind audit chỉ với PDF và reproducibility archive.
6. Đối chiếu từng finding với proof, code, data hoặc prose.
7. Sửa đúng finding đã được chứng minh.
8. Replay toàn bộ kiểm tra.
9. Chỉ kết thúc khi không còn blocker và mọi DoD axis đều pass.

Mỗi vòng được ghi trong `decision.tsv` với round, finding, evidence, change, verification, revert và trạng thái.

### Phase 5 — Release gate

- `verify_release.py` kiểm tra double-blind manifest, PII, URL, license, archive parity, page limit và font size.
- Kiểm tra ZIP bằng hash và test giải nén.
- Đọc lại PDF cuối bằng text extraction và rendered pages.
- Đối chiếu title, abstract, author list, COI, funding và AI disclosure với form venue.
- Ghi rõ điểm nào là limitation và điểm nào là future work.

## 5. Stopping rule

Không dùng điểm 7/10 làm điều kiện dừng. Dừng khi đồng thời đạt các điều kiện sau:

- Không còn mathematical hoặc statistical blocker đã được tái hiện.
- Claim-evidence matrix không có claim chính ở trạng thái `INCONCLUSIVE`.
- Confirmatory protocol đã freeze và replay pass.
- Cross-vendor audit mới không tìm thấy blocker chưa được giải quyết.
- Scope của Abstract, title và conclusion khớp với evidence.
- Release gate pass sau lần sửa cuối.

## 6. Thứ tự ưu tiên nếu nguồn lực hạn chế

1. Claim-evidence matrix và AI research audit.
2. Tách reviewer khỏi writer và thêm một họ model độc lập.
3. Sửa caption `a=0.82`, scale motivation và scope statement.
4. Thêm hình `d_s(m)`.
5. Chạy sensitivity study đã khóa.
6. Mở rộng sang vector hoặc dữ liệu bán thực nghiệm nếu mục tiêu là tăng external validity.

Mở rộng vector hoặc dữ liệu thực địa là một study extension riêng. Không gộp chúng vào confirmatory claim của bản v8 nếu chưa có protocol và dữ liệu được khóa trước.

## 7. Bàn giao

Bộ bàn giao cuối gồm manuscript PDF, reproducibility ZIP, source package, `claim-evidence-matrix.tsv`, `ai-research-audit.md`, freeze receipt, analysis receipt, release receipt và decision log. Không đưa log nội bộ chứa đường dẫn máy hoặc thông tin phiên vào gói double-blind.
