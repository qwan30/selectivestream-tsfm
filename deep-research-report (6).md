# SelectiveStream — Deep Research Round 3

## Deliverable hoàn chỉnh

Mình đã tạo **một dossier v3 độc lập, đầy đủ**, lấy toàn bộ dossier gốc làm nền thay vì rút gọn nó, rồi tích hợp các phát hiện của revision report thành specification thực tế. Dossier gốc cung cấp cấu trúc 16 mục, quyết định V0, kiến trúc, training, benchmark, compute, pilot, roadmap và reproducibility; revision report bổ sung các thay đổi quan trọng về novelty boundary, empirical utility, evaluation gates, provenance dataset, compute calibration và agent-executable workflow. fileciteturn2file1 fileciteturn2file0

**File cuối:** [Tải SelectiveStream_Research_Dossier_v3.md](sandbox:/mnt/data/SelectiveStream_Research_Dossier_v3.md)

Bản hiện tại có **1.810 dòng, 123.943 bytes**. SHA-256: `c00f2199433f0cafa69e6da80e28c48951d90d576e5aaba35c5058497d64b830`.

## Những phần đã được nâng cấp đáng kể

V3 giữ nguyên các quyết định lõi mà bạn yêu cầu: **Chronos-2 frozen teacher; direct GRU → ordinary KD → dual-state GRU → selective supervision; fixed inference weights; bounded persistent state; recurring-drift evaluation; 50-CU pilot gate và 600-CU planning ceiling**. Chronos-2 hiện được phát hành dưới Apache-2.0, model card mô tả checkpoint 120M parameters và khả năng univariate, multivariate, covariate forecasting; vì training sources công khai có liên quan tới GIFT-family data, dossier mới bắt buộc lập contamination record theo từng `(teacher checkpoint, dataset)`. citeturn832522search1turn832522search4turn832522search2

Novelty framing được siết chặt hơn. *Time Series Foundation Models on the Edge* đã đánh giá chín cấu hình trên stream tới một triệu bước và báo cáo TiRex-2 là cấu hình trong study đó đồng thời giữ constant refresh latency, constant memory và accuracy retention; paper báo khoảng 14 ms refresh trên GPU setup của họ và khoảng 120 ms trên Raspberry Pi 5. TiRex-2 bản thân là recurrent xLSTM TSFM hỗ trợ multivariate/covariates và được thiết kế cho streaming. Vì vậy, **constant-memory streaming không được dùng làm novelty claim của SelectiveStream**. citeturn539645academia0turn539645academia1

Boundary còn được thu hẹp bởi prior art về recurrent predictive state, distillation, fast/slow adaptation, recurring drift và adaptive context. Predictive-State Decoders đã dùng auxiliary future-prediction supervision cho hidden state; FSNet có fast/slow adaptation cùng associative memory; Continuous Evolution Pool nhắm trực tiếp recurring concept drift; DistilTS đã đặt TSFM distillation thành một line of work rõ ràng; và *Breaking Context Inertia* xử lý stale context trong non-stationary forecasting bằng adaptive context management. Vì vậy claim trung tâm trong v3 là câu hỏi hẹp hơn: **teacher-derived, drift-sensitive empirical history utility có giúp bounded recurrent state updates vượt architecture-matched direct training, ordinary KD và non-learned reset/context controls hay không**. citeturn867454search0turn867454academia7turn867454academia9turn539645academia2turn832522search0

## Evaluation, dataset và benchmark specification

V3 thay primary history intervention bằng **contiguous long-context versus recent-context truncation**. Teacher tại forecast origin chỉ nhìn dữ liệu quá khứ; future target chỉ được dùng offline sau đó để tính utility. Dossier phân biệt rõ đây là **empirical predictive utility**, không phải causal attribution. Block masking được giữ như secondary diagnostic chứ không còn là primary signal. Cùng với đó là synthetic oracle cases, sign-stability checks, teacher-quality checks, shuffled utility, sign-flipped utility và exact dual-state-no-utility control.

Dataset section giờ có provenance, version/license/split/horizon/contamination fields và lựa chọn theo tier. GIFT-Eval official card hiện mô tả 23 datasets, hơn 144.000 series và khoảng 177 triệu observations trên bảy domains và mười frequencies, với Apache-2.0 licensing trên dataset card. ETT source và mirrors được tách rõ; BitBrains được đưa vào cho server-monitoring story với 1.250 `fastStorage` VMs và 500 `Rnd` VMs; BizITObs được thêm như observability dataset có time series và event logs. citeturn832522search3turn335580search0turn335580search1turn335580search2turn335580search9turn335580search6

Dossier đưa ra một allocation có thể thực thi thay vì chỉ nói “test nhiều dataset”: pilot dùng **2 real datasets + controlled synthetic suite**; main evaluation nhắm **6–8 real dataset/configuration units trên ít nhất 3 domains**; held-out confirmation có **2 real units chưa dùng để tune**; synthetic suite đề xuất bốn generator families × ba drift schedules × hai mươi held-out seeds trước khi giảm theo pilot power analysis. Đây là **proposed experimental design**, không phải con số đã chứng minh là tối ưu.

TiRex-2 được xử lý riêng để tránh benchmark sai. Official open-source interface hiện thực hiện forecast từ supplied context, trong khi tài liệu dự án phân biệt dedicated incremental/no-recompute streaming functionality ở TiRex-2 PRO. Do đó v3 cấm gọi một rolling/sliding-window wrapper là **native streaming TiRex-2** và không cho phép claim superiority trên native streaming nếu chưa có implementation tương đương thật sự. citeturn323811search0turn323811search2turn323811search3turn323811search6turn323811search7

## Experimental rigor và compute plan

V3 có formal state/gate/loss equations, pseudocode, matched architecture/parameter/state/observation-budget controls, exact experiment stages, hyperparameter-search caps, primary/secondary estimands, stationary noninferiority gate, post-drift cumulative-excess-error gate, hierarchical/block bootstrap và pilot-derived power simulation. Nó cũng thêm preregistration locking, test-unlock conditions và automated leakage tests cho split overlap, future target access, state carry across forbidden boundaries, teacher cache contamination, synthetic oracle validity và metric implementation.

Teacher cache giờ có key/schema và arithmetic sizing cụ thể. Ví dụ, `1,000,000 origins × 24 horizon × 9 quantiles × 3 context variants × FP16` xấp xỉ **1.30 GB raw forecast payload** trước metadata; horizon 96 xấp xỉ **5.18 GB**. Các số này được đánh dấu là arithmetic estimates, không phải storage measurements.

Compute section không còn coi các CU/hour cũ là official constants. Google nói rõ accelerator availability và resource limits của Colab là dynamic; Pro+ có thể chạy liên tục tới 24 giờ khi còn đủ compute units. Google cũng mô tả việc compute units từ Google AI plan và Colab-native subscription có thể cùng tồn tại trong balance, trong khi Google AI Ultra hiện có các mức 1.000 hoặc 2.000 CCUs tùy plan. Vì vậy **600 CU được giữ như project planning ceiling**, không phải kết luận về balance thật, và v3 yêu cầu đo `examples/s`, `forecast-origins/s`, `CU/hour` và `origins/CU` trên workload giống nhau trước khi chọn T4/L4/A100. citeturn944256search0turn944256search2turn944256search3

## Agent-executable pipeline

Phần mới biến dossier thành input trực tiếp cho research agent: có DAG với các task như `LIT-001`, `DATA-001`, `DATA-002`, `SYN-001`, `BASE-001`, `CACHE-001`, `PILOT-001`, `GATE-001`, `METHOD-001`, `PREREG-001`, `TEST-001`, `PROFILE-001` và `REPRO-001`; mỗi task có dependencies, inputs, outputs, config/artifact requirements, automated tests, stop conditions, retry policy và human-approval boundaries.

Repository specification được mở rộng thành configs/manifests/artifacts/tests/benchmark/paper/demo layout; dataset manifest, evidence ledger, experiment manifest và cache manifest có required fields rõ ràng. Colab workflow có resumable checkpoints, immutable run IDs, persistent artifact storage và quy tắc phân biệt **infrastructure failure** với **scientifically negative result**: lỗi hạ tầng được retry cùng config; kết quả khoa học âm không được tự động hyperparameter-search cho tới khi “thắng”.

Dossier cũng có deployment contract cho local streaming demo, API/state lifecycle, profiler acceptance tests, 90-day roadmap với exit criteria và human gates. Quan trọng hơn, pipeline bắt buộc chứng minh tuần tự: failure mode tồn tại → reset/window không giải quyết hết → teacher utility có signal ổn định → ordinary KD có giá trị → selective supervision mới được train. Điều này giảm đáng kể nguy cơ bỏ compute vào một mechanism trước khi premise của nó được chứng minh.

## Final adversarial review

Mình đã giữ toàn bộ dossier gốc để không mất context/decision history, nhưng thêm một **V3 authoritative override notice ngay đầu file**: khi nội dung cũ và Round-3 specification xung đột, phần V3 ở cuối là authoritative. Revision report chỉ được sử dụng như nguồn phát hiện và requirements; file v2 mà report nhắc đến **không được giả định là đã truy cập**. fileciteturn2file0

Review cuối theo hai vai trò—independent paper reviewer và implementation agent—vẫn đánh giá đề tài là **research-executable nhưng chưa result-ready**. Các blocker còn lại được ghi rõ thay vì lấp bằng giả định: novelty saturation với work rất mới, TiRex-2 native-streaming comparability, validity/stability của empirical history utility, teacher pretraining contamination, paucity of real recurring-drift labels, effective sample size từ pilot và measured throughput/CU. Không có training run, checkpoint, benchmark score, latency result hay CU consumption nào được bịa hoặc trình bày như đã chạy.

**Bản đầy đủ để đưa thẳng vào research pipeline:** [SelectiveStream_Research_Dossier_v3.md](sandbox:/mnt/data/SelectiveStream_Research_Dossier_v3.md)