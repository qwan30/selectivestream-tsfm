# SelectiveStream — Research Dossier

**Ngày tổng hợp:** 25/11/2026  
**Trạng thái:** Đã chọn hướng nghiên cứu; chưa chạy pilot, chưa có checkpoint hoặc kết quả thực nghiệm.  
**Phạm vi:** Tổng hợp toàn bộ thông tin liên quan đến đề tài đã được thảo luận trong Deep Research, Literature Audit và các vòng trao đổi tiếp theo. Không bao gồm các đề tài khác trong danh sách 52 ý tưởng, ngoại trừ bối cảnh lựa chọn.  
**Nguồn lực:** Google Colab Pro+, Google AI Ultra 5x, hai tài khoản ChatGPT Plus, Hugging Face, GitHub, RTX 4050 Laptop 6GB, kinh nghiệm backend/AI agents. Thời gian dự kiến 2–4 tháng, roadmap chính 90 ngày.

> **Lưu ý về bằng chứng:** Tài liệu này tổng hợp thông tin và liên kết đã xuất hiện trong cuộc trao đổi ngày 25/11/2026; không phải một lượt systematic review hay xác minh nguồn mới. Các paper, ngày tháng, venue, checkpoint và thông số được ghi theo kết quả tra cứu trước đó, cần kiểm tra lại từ trang chính thức trước khi đưa vào manuscript. Mọi kiến trúc, loss, ngưỡng, dự toán và demo của SelectiveStream bên dưới là đề xuất, không phải kết quả đã đo. Không khẳng định tính mới tuyệt đối hoặc SOTA.

---

## Mục lục

1. [Quyết định nghiên cứu](#1-quyết-định-nghiên-cứu)
2. [Bối cảnh và bài toán thực tế](#2-bối-cảnh-và-bài-toán-thực-tế)
3. [Research question và giả thuyết](#3-research-question-và-giả-thuyết)
4. [Literature review và prior art](#4-literature-review-và-prior-art)
5. [Novelty audit](#5-novelty-audit)
6. [Kiến trúc SelectiveStream](#6-kiến-trúc-selectivestream)
7. [Training strategy và objective](#7-training-strategy-và-objective)
8. [Model, dataset và benchmark](#8-model-dataset-và-benchmark)
9. [Experimental design và metrics](#9-experimental-design-và-metrics)
10. [GPU và ngân sách Colab Pro+](#10-gpu-và-ngân-sách-colab-pro)
11. [Pilot 7 ngày](#11-pilot-7-ngày)
12. [Roadmap 90 ngày](#12-roadmap-90-ngày)
13. [Research-to-product](#13-research-to-product)
14. [Adversarial review và rủi ro](#14-adversarial-review-và-rủi-ro)
15. [Checklist triển khai và reproducibility](#15-checklist-triển-khai-và-reproducibility)
16. [Kết luận và decision log](#16-kết-luận-và-decision-log)

---

## 1. Quyết định nghiên cứu

### 1.1. Đề tài được chọn

**Working title:** *Learning What to Remember and Forget: Drift-Aware Predictive State Distillation for Streaming Time-Series Foundation Models*

**Short name:** SelectiveStream (tên làm việc, cần kiểm tra trùng tên trước khi release).

**Tên tiếng Việt:** Học cách ghi nhớ, lãng quên và tái sử dụng thông tin thông qua chưng cất trạng thái dự báo thích nghi với sự thay đổi phân phối trong dữ liệu chuỗi thời gian liên tục.

**Lĩnh vực:** Time-Series Foundation Models (TSFM), Knowledge Distillation (KD), recurrent models, State Space Models (SSM), streaming forecasting, distribution shift, edge AI, continual learning.

**Định hướng:** Nghiên cứu độc lập, không liên quan đến CoLink hay dự án công ty trước đó. Có training thực sự, không chỉ xây ứng dụng bằng API. Không bắt buộc dùng LLM, RL hay fine-tune mô hình hàng tỷ tham số.

### 1.2. Từ StreamDistill đến SelectiveStream

Deep Research ban đầu khảo sát hơn 20 nhóm lĩnh vực, đề xuất 52 candidate ideas, audit 15 ý tưởng và xây 5 proposal. StreamDistill đứng đầu bảng sàng lọc với 89/100. Các điểm là đánh giá định hướng, không phải điểm benchmark thực nghiệm.

| Hạng trong bảng sàng lọc | Ý tưởng | Điểm |
|---:|---|---:|
| 1 | StreamDistill — Constant-Memory Distillation for Streaming TSFMs | 89 |
| 2 | OutcomeAware-GUI — Action-Outcome Verification and Recovery | 87 |
| 3 | OpenSound-CL — Continual Open-Vocabulary Sound Localization | 86 |
| 4 | SemPlan-SLM — Tiny Learned Planner for Semantic Database Operators | 85 |
| 5 | SimRepair — Execution-Grounded Scientific Simulator Repair | 84 |

Điểm của một số đề tài thay đổi nhỏ trong ma trận đánh giá chi tiết. StreamDistill được chọn là Best Overall và Best Limited GPU vì có dữ liệu công khai, ground truth khách quan, model tương đối nhỏ, khả năng chạy local, và sản phẩm thực tế.

**Formulation ban đầu:** *Constant-Memory Distillation for Streaming Time-Series Foundation Models under Distribution Shift.* Một tên khác trong báo cáo là *Learning Persistent Predictive State: Constant-Memory Distillation of Time-Series Foundation Models for Streaming Forecasting*.

**Vấn đề sau literature audit:** constant-memory streaming, model nhỏ, knowledge distillation, recurrent forecasting, continual adaptation và fast/slow memory đều có prior art. Ghép các thành phần này không tự tạo thành đóng góp khoa học.

**Formulation đã chốt:** Không tập trung vào việc làm một TSFM nhỏ hơn đơn thuần. Tập trung vào học **giá trị dự báo của thông tin lịch sử** để quyết định cập nhật một persistent state có giới hạn: giữ gì, giảm ảnh hưởng của gì, và khai thác lại gì khi chế độ cũ quay trở lại.

### 1.3. Deliverables mục tiêu

- Một research paper về drift-aware predictive state distillation, hoặc một nghiên cứu thực nghiệm có giá trị nếu giả thuyết phương pháp không thành công.
- Một student model được train thực sự và checkpoint có thể chạy local.
- Một benchmark streaming (tên tạm StreamLongBench), dữ liệu/config sinh stream và evaluation protocol.
- GitHub repository tái lập thực nghiệm, profiler, training và inference code.
- Hugging Face model card, checkpoint, dataset hoặc dataset recipes nếu giấy phép cho phép.
- Working demo giám sát/dự báo streaming data với bộ nhớ state giới hạn.

---

## 2. Bối cảnh và bài toán thực tế

### 2.1. Ví dụ dễ hiểu: giám sát server

Một công ty vận hành 1.000 server 24/7. Mỗi server gửi CPU utilization, RAM, network traffic, nhiệt độ và disk I/O liên tục. Hệ thống muốn dự báo tài nguyên trong 30 phút tiếp theo để hỗ trợ phân bổ tài nguyên và tránh quá tải.

Giả sử dữ liệu có các chế độ sau (ví dụ minh họa, không phải kết quả thực nghiệm):

| Giai đoạn | Chế độ | CPU minh họa | Đặc điểm |
|---|---|---:|---|
| Ngày 1–10 | A — bình thường | Khoảng 30% | Pattern tải bình thường |
| Ngày 11–20 | B — cao điểm | Khoảng 75% | Quy luật và biên độ thay đổi |
| Ngày 21–30 | A quay lại | Khoảng 30% | Pattern cũ hữu ích trở lại |

Một hệ thống chỉ giữ lịch sử gần nhất có thể mất thông tin về chu kỳ cũ. Một hệ thống giữ toàn bộ lịch sử nhưng không biết chọn lọc có thể bị ảnh hưởng bởi dữ liệu không còn phù hợp. Một số kiến trúc attention cần chi phí tăng theo retained context; sliding window hoặc truncation giữ chi phí cố định nhưng có thể đánh đổi chất lượng. Recurrent models đã có state cố định, nhưng câu hỏi là **state đó có lưu đúng thông tin cần thiết và cập nhật hợp lý không?**

Không giả định mọi model thông thường sẽ thất bại. Đây là vấn đề cần tái hiện bằng thí nghiệm với các baseline mạnh. Model không thể biết trước một drift bất ngờ nếu không có tín hiệu quan sát hoặc covariates dự báo được; mục tiêu là phản ứng tốt sau khi tín hiệu xuất hiện, không phải dự báo hoàn hảo bằng cách nhìn trước tương lai.

### 2.2. Các ứng dụng có thể khai thác

| Lĩnh vực | Input | Output hoặc giá trị |
|---|---|---|
| Cloud/server monitoring | CPU, RAM, traffic, I/O | Dự báo tải, hỗ trợ autoscaling và cảnh báo quá tải |
| Industrial IoT | Nhiệt độ, áp suất, độ rung | Dự báo sensor signals, hỗ trợ giám sát thiết bị |
| Năng lượng | Điện năng theo thời gian | Dự báo nhu cầu, hỗ trợ điều độ |
| Networking | Throughput, latency, traffic | Dự báo biến động tải |
| Giao thông | Lưu lượng, tốc độ | Dự báo congestion |
| Môi trường | Weather measurements | Dự báo đa biến |

Ứng dụng bảo trì dự đoán/anomaly alert là hướng downstream: cần ground truth sự cố và đánh giá riêng; dự báo tốt không tự chứng minh khả năng phát hiện hỏng hóc.

**Use case nên ưu tiên để demo:** server/resource monitoring hoặc điện năng. Chưa cam kết có dữ liệu production hợp lệ; pilot dùng dữ liệu công khai và streams mô phỏng có oracle.

### 2.3. Các khái niệm nền tảng

- **Time series:** quan sát theo trật tự thời gian, có thể một biến hoặc nhiều biến.
- **Forecasting:** dự đoán các quan sát tương lai từ dữ liệu đến thời điểm hiện tại.
- **TSFM:** model được pretrain trên nhiều chuỗi thời gian, có khả năng generalize/zero-shot tùy model.
- **Streaming forecasting:** dữ liệu đến tuần tự, hệ thống cập nhật dự báo trong quá trình vận hành.
- **Persistent state:** biểu diễn được duy trì qua các bước, không phải mỗi lần khởi tạo lại từ toàn bộ lịch sử.
- **Distribution/concept drift:** quá trình hoặc quan hệ sinh dữ liệu thay đổi theo thời gian; thay đổi mean/variance chỉ là một số dạng có thể gặp.
- **Recurring drift:** chế độ hoặc quy luật trước đây quay lại.
- **Knowledge distillation:** student học từ teacher thông qua target dự báo, distribution hoặc representation.
- **Continual learning:** thích nghi theo thời gian; phân biệt state update tại inference với weight update có supervision.
- **O(1) memory theo stream length:** state có kích thước cố định khi số bước thời gian tăng, với số biến, model và cấu hình được giữ cố định. Không đồng nghĩa tổng RAM của hệ thống bằng state size hoặc độc lập với số lượng streams.

---

## 3. Research question và giả thuyết

### 3.1. Câu hỏi trung tâm

> Can a bounded recurrent state learn what to remember, forget, and recover under evolving data-generating processes?

Cụ thể hơn: liệu supervision từ một frozen TSFM teacher có giúp student recurrent học được cách duy trì thông tin lịch sử hữu ích và loại bỏ ảnh hưởng lỗi thời tốt hơn so với student train trực tiếp, trong cùng giới hạn state và compute, khi gặp drift chưa thấy trong training?

### 3.2. Các câu hỏi phụ (đề xuất để triển khai)

- **RQ1 — Failure diagnosis:** Existing streaming TSFMs/recurrent predictors có stale-state failure đáng kể dưới abrupt, gradual và recurring drift không? Full-history, reset state và rolling window giải quyết được đến đâu?
- **RQ2 — Distillation utility:** Distillation có đem lại lợi ích so với direct supervised training khi student architecture, data, budget và tuning tương đương không?
- **RQ3 — Predictive state sufficiency:** Phần thông tin nào trong lịch sử dài giúp dự báo tốt hơn, và lợi ích đó thay đổi như thế nào khi regime thay đổi?
- **RQ4 — Selective state update:** Training objective dựa trên giá trị lịch sử có cải thiện thích nghi và phục hồi sau recurring drift so với ordinary KD, GRU/xLSTM gating và heuristic reset không?
- **RQ5 — Deployment:** Có giữ được chất lượng dự báo với fixed state và chi phí cập nhật không tăng theo stream length không? Trade-off giữa accuracy, memory và latency là gì?

### 3.3. Giả thuyết

- H1: Teacher có thể cung cấp tín hiệu về predictive information trong lịch sử dài mà direct-trained student chưa khai thác được đầy đủ.
- H2: Selective state supervision giúp giảm post-drift forecasting error và recovery time so với ordinary distillation hoặc heuristic reset, ở cùng state budget.
- H3: Tách thông tin ổn định dài hạn khỏi thông tin regime hiện tại có thể hữu ích cho recurring drift, nhưng chỉ nếu dữ liệu và state budget cho phép lưu thông tin cần thiết.
- H4: Persistent-state student có thể giữ memory/update latency ổn định theo stream length; quality retention không được mặc định mà phải đo.

**Null/falsification:** Nếu direct GRU, ordinary KD, TiRex-2 hoặc reset/window baselines đạt chất lượng tương đương hay vượt trội ở cùng memory/compute budget, thì hypothesis về lợi ích đặc thù của phương pháp không được hỗ trợ.

---

## 4. Literature review và prior art

### 4.1. Nhóm gần nhất — bắt buộc đọc trước

| ID | Paper / nguồn | Năm, trạng thái theo audit trước | Liên quan và hàm ý |
|---|---|---|---|
| P01 | [Time Series Foundation Models on the Edge](https://arxiv.org/abs/2611.30404) | 2026-11-23, preprint; workshop theo thông tin trước | Đo accuracy, latency, RAM, năng lượng trên long streams. Trong 9 configurations, TiRex-2 được báo cáo là cấu hình duy nhất đạt đồng thời constant memory, constant refresh latency và accuracy retention. Constant-memory forecasting không còn là novelty độc lập. Toàn văn chưa được truy cập trực tiếp trong audit trước. |
| P02 | [TiRex-2: Generalizing TiRex to Multivariate Data and Streaming](https://arxiv.org/abs/2607.01204) | 2026-07-01; NeurIPS 2026 Oral theo trang dự án, cần xác minh | xLSTM, multivariate, covariates và streaming. Baseline trọng tâm; phải kiểm tra incremental API. [Project](https://nx-ai.github.io/tirex-2/) · [HF](https://huggingface.co/NX-AI/TiRex-2) |
| P03 | [Distilling Time Series Foundation Models for Efficient Forecasting — DistilTS](https://arxiv.org/abs/2601.12785) | 2026, arXiv | KD chuyên cho TSFMs; không thể claim mới chỉ vì distill TSFM. |
| P04 | [REDNet: Two-stage Knowledge Distillation for Robust Edge Time Series Forecasting](https://doi.org/10.1016/j.patrec.2026.08.011) | 2026, Pattern Recognition Letters | Pretrained teacher → compact edge student; distillation biểu diễn temporal và output. Baseline bắt buộc. Audit trước chủ yếu dựa trên phần công khai. |
| P05 | [KDAS — Attention-based Experience Replay for Knowledge Distillation](https://doi.org/10.1016/j.ins.2026.124241) | 2026, Information Sciences; Besnard & Ragot theo báo cáo | Self-KD, bounded replay, delayed supervision, attention chọn lịch sử; báo cáo 20 multivariate datasets. Replay buffer khác recurrent inference state. |
| P06 | [The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs](https://arxiv.org/abs/2611.14357) | 2026-11-10, preprint/workshop theo audit | Train head để conditioning recurrent initial state của TiRex khi backbone cố định. State encoding là chủ đề đã có prior art. |
| P07 | [Breaking Context Inertia: Adaptive Context Management for Time Series Foundation Models in Non-stationary Environments](https://www.sciencedirect.com/science/article/pii/S0925231226015274) | 2026, Neurocomputing | Lịch sử lỗi thời có thể gây hại; adaptive context không cần weight update. Training-free baseline quan trọng. DOI được ghi trước: [10.1016/j.neucom.2026.134129](https://doi.org/10.1016/j.neucom.2026.134129), cần đối chiếu. |
| P08 | [Why Do Time Series Models Need Long Context Windows?](https://arxiv.org/abs/2606.01999) | 2026-06 | Long context có ích để nhận biết data-generating process, không chỉ long-range dependency. Động cơ nghiên cứu predictive state sufficiency. |
| P09 | [Continuous Evolution Pool: Taming Recurring Concept Drift in Online Time Series Forecasting](https://arxiv.org/abs/2506.14790) | 2025 preprint | Recurring drift; thích nghi khi pattern cũ quay trở lại. Baseline bắt buộc cho claim recovery. |
| P10 | [When to Trust, How to Distill: Multi-Foundation-Model Guidance](https://experts.umn.edu/en/publications/when-to-trust-how-to-distill-multi-foundation-model-guidance-for-/) | KDD 2026 theo audit trước | Nghiên cứu khi nào nên tin teacher khi distill scientific time-series. Phải phân biệt chọn teacher đáng tin với học chọn thông tin lịch sử cho state. |

### 4.2. Recurrent architecture, small TSFM và streaming

| ID | Paper | Năm | Nội dung liên quan |
|---|---|---:|---|
| P11 | [Reverso: Efficient Time Series Foundation Models for Zero-shot Forecasting](https://arxiv.org/abs/2602.17634) | 2026 | Convolution + linear RNN; báo cáo model nhỏ hơn Transformer rất nhiều vẫn cạnh tranh được. Small size không đủ novelty. |
| P12 | [TiRex: Zero-Shot Forecasting Across Long and Short Horizons](https://arxiv.org/abs/2505.23719) | 2025 | xLSTM TSFM, 35M parameters theo audit. [HF](https://huggingface.co/NX-AI/TiRex) |
| P13 | [FlowState: Sampling-Rate-Equivariant Time-Series Forecasting](https://proceedings.mlr.press/v306/graf26a.html) | 2026 | State-space forecasting qua sampling rates. |
| P14 | [TimeMachine: A Time Series is Worth 4 Mambas](https://arxiv.org/abs/2403.09898) | 2024 | Mamba cho multivariate forecasting; linear scaling. |
| P15 | [Is Mamba Effective for Time Series Forecasting?](https://arxiv.org/abs/2403.11144) | 2024 | Selective SSM cho forecasting. |

### 4.3. Time-series knowledge distillation

| ID | Paper | Năm | Nội dung liên quan |
|---|---|---:|---|
| P16 | [TimeDistill](https://arxiv.org/abs/2502.15016) | 2025 | Cross-architecture KD sang MLP. |
| P17 | [Architecture-agnostic Output-space Distillation from TSFMs](https://www.sciencedirect.com/science/article/pii/S0925231226029036) | 2026 | Output-level distillation, không yêu cầu cùng architecture. |
| P18 | [TAM: Task-Aware Memory Distillation](https://arxiv.org/abs/2610.11617) | 2026 | Historical teacher supervision với memory budget trong training; cần phân biệt với persistent inference state. |
| P19 | [Latency-Constrained Distillation and Dynamic Pruning](https://www.mdpi.com/1099-4300/28/10/1104) | 2026 | Tối ưu forecasting và latency. |
| P20 | [A Predictive Approach to Enhance Time-Series Forecasting](https://www.nature.com/articles/s41467-025-63786-4) | 2025 | Future-guided learning, teacher supervision trong training. |
| P21 | [Timestamp-Guided Knowledge Distillation](https://pmc.ncbi.nlm.nih.gov/articles/PMC12349282/) | 2025 | Sensor/time-series KD, robustness. |
| P22 | [Meta-contrastive Task Adaptation for Time Series Forecasting](https://www.sciencedirect.com/science/article/pii/S156625352600117X) | 2026 | Meta-learning, contrastive learning, dual teacher. |
| P23 | [Distillation Enhanced Time Series Forecasting with Momentum Contrastive Learning](https://doi.org/10.1016/j.ins.2024.120712) | 2024 | Chuyển giao biểu diễn giữa subsequences. |
| P24 | [Online Spatio-temporal Forecasting with Masked Teacher–Student Learning](https://www.sciencedirect.com/science/article/pii/S0893608026010853) | 2026 | Teacher–student, replay, online adaptation. |

### 4.4. Continual learning, distribution shift và online forecasting

| ID | Paper | Năm | Nội dung liên quan |
|---|---|---:|---|
| P25 | [Learning Fast and Slow for Online Time Series Forecasting — FSNet](https://arxiv.org/abs/2202.11672) | 2023 | Fast/slow adaptation; không thể claim dual-state concept là mới. |
| P26 | [PROCEED: Proactive Model Adaptation Against Concept Drift](https://arxiv.org/abs/2412.08435) | 2025, KDD theo audit | Concept drift và delayed feedback. |
| P27 | [LEAF: Learning to Extrapolate and Adjust](https://ijcai.org/proceedings/2025/542) | 2025 | Meta-learning xử lý macro/micro drift. |
| P28 | [AdapTS: Lightweight Online Adaption for TSFM Forecasts](https://arxiv.org/abs/2502.12920) | 2025 | Lightweight online adaptation cho TSFM. |
| P29 | [TAFAS: Battling the Non-stationarity in Time Series Forecasting](https://arxiv.org/abs/2501.04970) | 2025 | Test-time adaptation, Chronos evaluation theo audit. |
| P30 | [PADRE: Beyond Uniform Updates](https://ijcai.org/proceedings/2026/503) | 2026 | Drift, delayed feedback. |
| P31 | [Online Certificate-Driven Calibration under Distribution Shift](https://proceedings.mlr.press/v337/huang26b.html) | 2026 | Calibration dưới shift. |
| P32 | [A Survey on Machine Learning for Streaming Time Series Forecasting](https://doi.org/10.1016/j.cosrev.2026.101031) | 2026 | Survey streaming/adaptive/continual forecasting. |
| P33 | [Continual Learning for Time Series Forecasting: A First Survey](https://www.mdpi.com/2673-4591/68/1/49) | 2024 | Stability–plasticity, experience replay. |

**Repository:** [SJTU-DMTai/OnlineTSF](https://github.com/SJTU-DMTai/OnlineTSF). Audit trước ghi nhận framework so sánh PROCEED, SOLID, OneNet, FSNet, DER++ và Experience Replay; cần xem protocol để tránh information leakage và chọn baseline khả thi.

### 4.5. Cross-architecture distillation: Transformer → RNN/SSM

| ID | Paper | Năm | Nội dung liên quan |
|---|---|---:|---|
| P34 | [Transformers to SSMs: Distilling Quadratic Knowledge to Subquadratic Models — MOHAWK](https://proceedings.neurips.cc/paper_files/paper/2024/hash/3848fef259495bfd04d60cdc5c1b4db7-Abstract-Conference.html) | 2024, NeurIPS theo audit | Transformer → Mamba-2. [Code](https://github.com/goombalab/phi-mamba) |
| P35 | [The Mamba in the Llama](https://proceedings.neurips.cc/paper_files/paper/2024/hash/723933067ad315269b620bc0d2c05cba-Abstract-Conference.html) | 2024, NeurIPS theo audit | Transformer → hybrid Mamba. |
| P36 | [LoLCATs: On Low-Rank Linearizing of Large Language Models](https://arxiv.org/abs/2410.10254) | 2024 | Low-rank linearization và attention transfer. |
| P37 | [Attention to Mamba: A Recipe for Cross-Architecture Distillation](https://machinelearning.apple.com/research/attention-mamba-distillation) | 2026 | Recipe chuyển giao Transformer sang Mamba. |

Các paper nhóm này không nhất thiết nghiên cứu forecasting; liên quan ở phương pháp kiến trúc/KD. Không được suy diễn rằng chúng đã giải quyết recurring drift của TSFM.

### 4.6. Thứ tự đọc 12 paper quan trọng nhất

- [ ] P01 — Time Series Foundation Models on the Edge
- [ ] P02 — TiRex-2
- [ ] P03 — DistilTS
- [ ] P04 — REDNet
- [ ] P05 — KDAS
- [ ] P08 — Why Do Time Series Models Need Long Context Windows?
- [ ] P06 — The Unused Input
- [ ] P07 — Breaking Context Inertia
- [ ] P11 — Reverso
- [ ] P25 — FSNet
- [ ] P09 — Continuous Evolution Pool
- [ ] P34 — MOHAWK

Sau đó đọc P10, P18, P24, P26 và P28–P30 để xác định overlap về teacher selection, historical supervision và adaptation.

**Mẫu ghi chú mỗi paper:** citation chính thức; version/date/venue; research question; architecture; loss; data; train/inference state; online feedback; drift protocol; baseline; metrics; limitations; overlap với SelectiveStream; gap có bằng chứng; repository/checkpoint/license; kết luận về novelty. Không gọi preprint là peer-reviewed nếu chưa xác minh.

**Search queries cần dùng khi tiếp tục audit** (đề xuất): `predictive state distillation time series`, `recurrent state distillation forecasting concept drift`, `teacher context selection streaming forecasting`, `predictive sufficient state recurring concept drift`, `bounded memory continual time series forecasting knowledge distillation`, `history utility state update forecasting`, `recurrent state stale context drift`. Đọc cả backward/forward citations của P01–P10. Chưa có bằng chứng audit exhaustive.

---

## 5. Novelty audit

### 5.1. Những claim không nên sử dụng

| Claim | Trạng thái theo audit trước |
|---|---|
| First constant-memory time-series forecasting model | Đã có prior art, đặc biệt TiRex-2 |
| First small edge forecasting model | Đã có TiRex, Reverso, REDNet và nhiều model khác |
| First knowledge distillation for TSFMs | Đã có DistilTS, REDNet và liên quan |
| First transformer-to-SSM distillation | Đã có MOHAWK, Mamba in the Llama, LoLCATs |
| First bounded-memory continual forecasting | Đã có KDAS và các online learning methods |
| First fast/slow memory mechanism | FSNet đã có ý tưởng fast/slow adaptation |
| First recurring concept drift solution | Continuous Evolution Pool và related methods |
| First method biết khi nào nên tin teacher | Khi nào tin teacher đã được nghiên cứu, ví dụ P10 |

### 5.2. Ma trận phạm vi nghiên cứu

Ký hiệu: ✓ = trọng tâm đã nhận diện; ~ = liên quan một phần; – = chưa xác định là trọng tâm, **không có nghĩa paper không làm**. Ma trận sơ bộ từ audit trước, cần đối chiếu methods/full texts.

| Paper | TSFM KD | State O(1) | Streaming | Drift | Continual |
|---|:---:|:---:|:---:|:---:|:---:|
| TiRex-2 | – | ✓ | ✓ | – | – |
| TSFMs on the Edge | – | ✓ | ✓ | – | – |
| DistilTS | ✓ | – | – | – | – |
| REDNet | ✓ | – | – | – | – |
| KDAS | ~ | – | ✓ | ✓ | ✓ |
| Reverso | – | ~ | – | – | – |
| PROCEED | – | – | ✓ | ✓ | ✓ |
| TAM | ~ | – | – | – | – |
| MOHAWK | – | ✓ | – | – | – |
| SelectiveStream (đề xuất) | ✓ | ✓ | ✓ | ✓ | ~ (state adaptation trước; weight updates tùy kết quả) |

### 5.3. Khoảng trống tiềm năng

**Research gap cần xác minh:** có thể học giá trị dự báo của từng phần thông tin lịch sử bằng tín hiệu từ teacher/context interventions, sau đó chuyển tín hiệu này thành chính sách cập nhật persistent recurrent state có kích thước cố định, sao cho vừa thích nghi với regime mới vừa tận dụng lại thông tin còn hữu ích từ regime cũ hay không?

Điểm phân biệt với các công trình hiện tại có thể nằm ở **training objective**, **controlled history interventions**, **streaming state evaluation protocol** và kết quả thực nghiệm dưới cùng memory budget. Không đủ nếu contribution chỉ là thêm một gate vào GRU rồi chạy benchmark forecasting.

### 5.4. Novelty statement dự thảo (chỉ dùng sau khi xác minh)

> We investigate whether the predictive value of historical information, estimated through teacher-guided context interventions, can supervise bounded recurrent state updates under distribution shift. We evaluate whether this supervision improves adaptation and recovery on long, chronological streams relative to direct training, standard distillation, and existing streaming/adaptation baselines at matched memory budgets.

Không sử dụng "first", "novel" hoặc "state-of-the-art" trước khi hoàn tất audit và có kết quả. Nếu không tìm được khác biệt đủ rõ, pivot sang nghiên cứu phân tích **predictive state sufficiency**: khi nào lịch sử dài hữu ích, khi nào gây hại, và mức thông tin có thể lưu dưới state budget nào.

---
## 6. Kiến trúc SelectiveStream

### 6.1. Thiết kế tổng thể

Đề xuất gồm một **frozen teacher TSFM**, một **student recurrent forecasting model**, một **learned state gate** và forecasting head. Teacher chỉ tham gia training/target generation; inference chỉ dùng student.

```mermaid
flowchart TD
    X[Streaming observations] --> E[Student temporal encoder]
    X -. training only .-> T[Frozen TSFM teacher]
    T -. forecasts with context interventions .-> L[Training objectives]
    E --> G[Learned state gate]
    G --> F[Fast state: current regime]
    G --> S[Slow state: persistent information]
    F --> H[Forecasting head]
    S --> H
    H --> Y[Multi-horizon forecast]
    F --> G
    S --> G
    H -. supervision .-> L
```

### 6.2. Thành phần

| Thành phần | Vai trò | Ghi chú |
|---|---|---|
| Input | Mỗi observation hoặc block thời gian mới, mask, covariates nếu có | Không đưa future target vào input inference |
| Temporal encoder | Chuyển quan sát thành features | Bắt đầu đơn giản; tránh phụ thuộc custom kernels |
| Fast state | Thông tin về regime hiện tại | Thích nghi nhanh, có thể giảm ảnh hưởng dữ liệu cũ |
| Slow state | Pattern ổn định hoặc thông tin lịch sử vẫn hữu ích | Không phải kho lưu toàn bộ các regime; có giới hạn capacity |
| Learned state gate | Điều chỉnh cập nhật/giữ state | Nơi thử nghiệm supervision dựa trên predictive utility |
| Forecasting head | Dự báo nhiều horizons, point hoặc quantile | Đồng nhất output với baseline |
| Frozen teacher | Cung cấp forecasts có context khác nhau | Cache offline; không cần teacher trong deployment |

### 6.3. State transition: cách hình thức hóa đề xuất

Đây là **một diễn giải kỹ thuật sơ bộ**, bổ sung để có thể bắt đầu triển khai; chưa phải phương pháp được chọn cuối cùng.

Gọi observation tại thời điểm t là `x_t`, feature là `z_t`, fast state là `f_t`, slow state là `s_t`.

```text
z_t = Encoder(x_t, observed_covariates_t, missing_mask_t)
(g_f, g_s) = Gate(z_t, f_{t-1}, s_{t-1})
f_t = UpdateFast(z_t, f_{t-1}, s_{t-1}, g_f)
s_t = UpdateSlow(z_t, f_t, s_{t-1}, g_s)
y_hat[t+1:t+H] = ForecastHead(f_t, s_t)
```

Ví dụ minh họa cho gated update:

```text
h_t = (1 - g_t) * h_{t-1} + g_t * candidate_t
```

Đây là một cơ chế đã phổ biến trong recurrent networks, không phải novelty. Cần kiểm chứng **supervision điều khiển gate** tạo ra lợi ích gì so với gates học qua forecasting loss thông thường.

- **Remember:** duy trì thông tin có utility cao đối với dự báo.
- **Forget:** giảm hoặc triệt tiêu ảnh hưởng của thông tin không còn phù hợp; không nhất thiết xóa vật lý.
- **Recover:** khai thác lại thông tin *còn tồn tại trong state* khi regime cũ quay lại. Không thể phục hồi thông tin đã mất hoàn toàn hoặc nhớ vô hạn các chế độ.

### 6.4. Scope phiên bản đầu tiên (V0)

**Đã khuyến nghị:** weights cố định tại inference; chỉ cập nhật state theo luồng dữ liệu. Không thêm online fine-tuning, continual weight updates, external vector store hoặc unbounded replay trong V0.

Bắt đầu với GRU direct-training và GRU ordinary-KD, sau đó mới thêm learned selective gate. Có thể thử xLSTM/SSM nếu baseline xác nhận research gap. Student mục tiêu 10–50M parameters cho quy mô paper; pilot có thể nhỏ hơn đáng kể. Không tăng kích thước chỉ vì GPU mạnh hơn.

**V1 (optional):** bounded replay, adapters, delayed-supervision update nếu V0 cho thấy state adaptation có lợi và online weight updates giải quyết một gap bổ sung. Cần tính toàn bộ memory dành cho buffers, optimizer states và adapters nếu bật V1.

### 6.5. Giới hạn memory và latency

- Fixed state size theo stream length, với channel count, batch size, forecast horizon và weights cố định.
- Có thể thử state dimensions 32/64/128/256; target 64 KiB/stream chỉ là một thông số demo minh họa trước đây, không phải yêu cầu đã đo hoặc chọn chính thức.
- Report riêng: model weights, persistent state per stream, input buffer, output buffers, temporary activations, runtime overhead, peak RSS/VRAM, training memory.
- Nếu có N streams độc lập, state storage thường tăng theo N. O(1) không có nghĩa là miễn phí khi số lượng server tăng.
- Refresh/update latency đo theo mỗi step hoặc chunk; forecast generation và update frequency phải giữ công bằng khi so sánh. Không lấy training complexity làm inference complexity.

---

## 7. Training strategy và objective

### 7.1. Quy trình train

1. Chọn teacher checkpoint và đóng băng weights; ghi lại version/hash, config, context limit, forecast horizon, preprocessing, license.
2. Tạo chronological training streams từ public datasets và synthetic generators.
3. Sinh teacher targets ở nhiều phiên bản context hợp lệ, cache offline theo stream/time/checkpoint/config.
4. Train direct recurrent student từ ground truth (baseline).
5. Train student với ordinary prediction/output KD, giữ architecture và training budget tương đương (baseline).
6. Train student có predictive-utility supervision cho state updates (proposed method).
7. Đo held-out streams, recurring drift, long-stream memory scaling và ablation.
8. Chỉ mở rộng teacher, student, online weight adaptation nếu có tín hiệu thực nghiệm tích cực.

### 7.2. Teacher context interventions

Tại mỗi forecast origin t, chỉ dùng quan sát có sẵn đến t. Ví dụ tạo các context sau:

| Intervention | Context cung cấp cho teacher | Câu hỏi |
|---|---|---|
| Full | Long retained context trong giới hạn teacher | Lịch sử dài có hữu ích không? |
| Recent | Last W observations | Dữ liệu gần nhất có đủ không? |
| Filtered | Bỏ/mask một số history blocks theo protocol | Block cũ giúp hay làm hại dự báo? |
| Reset | Chỉ context sau một reset boundary hợp lệ | Lãng quên state có tốt hơn không? |

Ground truth tương lai chỉ được dùng **sau khi xuất hiện** hoặc trong offline training để xác định forecast quality/targets. Nếu sử dụng true drift boundary để reset hoặc filter, đánh dấu là **oracle upper bound**; không cho proposed method sử dụng oracle information tại inference nếu baseline không được dùng.

**Cách lượng hóa predictive utility (gợi ý triển khai, chưa được xác minh):**

```text
u_t = Error(teacher_short, y_future) - Error(teacher_long, y_future)
```

- `u_t > 0`: long context tốt hơn short context trên forecast cụ thể.
- `u_t < 0`: long context làm dự báo kém hơn.
- `u_t ≈ 0`: chưa thấy lợi ích rõ từ việc giữ lịch sử dài.

Có thể so sánh các block ablation để xác định utility của lịch sử. Đây là empirical utility dưới teacher/protocol cụ thể, không mặc định là causal attribution hoặc ground-truth importance của từng observation. Chú ý context interventions có thể tạo out-of-distribution inputs cho teacher.

### 7.3. Loss function

Formulation trong cuộc trao đổi:

$$\mathcal{L}=\mathcal{L}_{forecast}+\lambda_1\mathcal{L}_{distill}+\lambda_2\mathcal{L}_{memory}$$

| Loss | Mục tiêu |
|---|---|
| Forecast loss | Gần ground truth (MAE/MSE hoặc quantile/pinball loss tùy forecast type) |
| Distill loss | Chuyển giao forecast outputs/distributions hữu ích từ teacher |
| Memory loss | Dạy student cập nhật state theo thông tin lịch sử có giá trị dự báo |

Formulation StreamDistill trong Deep Research còn có multi-horizon và state-consistency loss:

$$L=L_{forecast}+\lambda_1 L_{teacher}+\lambda_2 L_{multi-horizon}+\lambda_3 L_{state-consistency}$$

Không cần match trực tiếp teacher hidden dimensions. Có thể dùng multi-horizon future-prediction vector hoặc future probes làm target.

**Đề xuất hướng cụ thể hóa memory loss:** dùng `u_t` làm target cho một utility-prediction head hoặc soft gate supervision; kết hợp với teacher forecasts từ các context khác nhau và đo gate ablation. Cần thiết kế sao cho head và gate thực sự thay đổi cách state được sử dụng; dự đoán utility chính xác không tự đảm bảo forecasting tốt hơn. Không coi công thức này là final objective trước pilot và literature audit về predictive state distillation.

### 7.4. Training settings ban đầu (đề xuất, không phải thông số tối ưu)

| Hạng mục | Thiết lập khởi điểm |
|---|---|
| Framework | PyTorch; GRU baseline trước; dùng official teacher API |
| Teacher | Chronos-2 frozen |
| Student | GRU nhỏ, sau đó GRU dual state có gate |
| Precision | BF16 trên L4/A100 nếu model hỗ trợ; FP32/FP16 tùy GPU và ổn định số học |
| Optimizer | AdamW; tune learning rate trên chronological validation |
| State carry | Truyền state theo chronology; truncated BPTT cho training streams nếu cần |
| Context lengths | 128 / 512 / 2,048 là mốc thử ban đầu trong Deep Research; điều chỉnh theo sampling rate, teacher limits |
| Seeds | 3 ở pilot, hướng đến ít nhất 5 cho main runs nếu đủ compute |
| Early stopping | Validation only, không xem test để chọn hyperparameters |
| Checkpoints | Lưu ra persistent storage định kỳ; resume được sau Colab disconnect |
| Training budget | Cùng số observations hoặc budget được định nghĩa trước khi so sánh; report cả training/inference cost |

Truncated BPTT có thể làm giới hạn khả năng học long-range dependencies; cần ghi rõ sequence length, detachment và state reset policy. Không sử dụng train/test carry state sai ranh giới, hoặc train lại bằng test targets trong offline protocol.

---

## 8. Model, dataset và benchmark

### 8.1. Model và tài nguyên có sẵn

| Model | Vai trò | Nguồn |
|---|---|---|
| Chronos-2 | Teacher chính, 120M parameters theo audit | [Paper](https://arxiv.org/abs/2510.15821), [HF](https://huggingface.co/amazon/chronos-2), [GitHub](https://github.com/amazon-science/chronos-forecasting) |
| TimesFM-3 | Teacher bổ sung / baseline | [Google Research](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/) |
| Timestral | Teacher bổ sung | [Mistral AI](https://mistral.ai/news/timestral/) |
| TiRex | Recurrent TSFM, 35M theo audit | [Paper](https://arxiv.org/abs/2505.23719), [HF](https://huggingface.co/NX-AI/TiRex) |
| TiRex-2 | Baseline streaming quan trọng nhất | [Paper](https://arxiv.org/abs/2607.01204), [Project](https://nx-ai.github.io/tirex-2/), [HF](https://huggingface.co/NX-AI/TiRex-2) |
| Reverso | Small efficient TSFM baseline | [Paper](https://arxiv.org/abs/2602.17634) |
| FlowState | State-space baseline | [Paper](https://proceedings.mlr.press/v306/graf26a.html) |
| Custom GRU/LSTM/xLSTM/SSM | Student hoặc matched-architecture baseline | PyTorch / repo tương ứng |
| PatchTST-like small model | Window-based forecasting baseline | Cần chọn implementation và citation khi triển khai |

**Blocker quan trọng:** Audit trước ghi nhận TiRex-2 open-source API chưa cung cấp incremental state-carrying forecast. Phải kiểm tra tình trạng thực tế ngay ngày đầu. Nếu không dùng được API streaming, ghi rõ baseline chỉ là windowed inference, hoặc tái hiện incremental state với code chính thức nếu có thể. Không gọi một sliding-window wrapper là native streaming, và không khẳng định đã vượt TiRex-2 nếu không có phép so sánh hợp lệ.

TimesFM-3, Timestral, FlowState chỉ là ứng viên; cần xác minh checkpoint availability, license và API. Không tải tất cả trước khi xác định baseline chính.

### 8.2. Dataset

| Dataset | Vai trò | Lưu ý |
|---|---|---|
| [GIFT-Eval](https://huggingface.co/datasets/Salesforce/GiftEval) | Cross-domain forecasting/generalization benchmark | Theo audit trước: 23 datasets, >144k time series, khoảng 177M points; kiểm tra version và contamination |
| Electricity / ECL | Điện năng, seasonal patterns và real chronological streams | Split theo thời gian |
| ETTh1, ETTh2, ETTm1, ETTm2 | Dữ liệu máy biến áp; sampling rates khác nhau | Không random overlapping windows qua các split |
| Weather | Multivariate weather measurements | Kiểm tra frequency/missingness |
| Traffic | Lưu lượng giao thông | Held-out series nếu phù hợp |
| LEAF datasets | Real-world drift, gồm tiêu thụ điện theo báo cáo trước | Xác minh từ paper/repo P27 |
| Custom Synthetic Streams | Controlled drift, recurring regimes, long-history utility | Có oracle và generator parameters; không đại diện đầy đủ production |

**Pilot:** 2 public datasets (ưu tiên Electricity và ETT hoặc Weather) + controlled synthetic streams. Không tải toàn bộ benchmark trước khi pipeline chạy đúng. Main scale ban đầu từ Deep Research: khoảng 10^6 time points pilot, hướng đến 10^8 points nếu đáng mở rộng. Số lượng này là ước lượng thiết kế, không phải dataset đã xây.

### 8.3. StreamLongBench (tên làm việc)

Benchmark nhằm đánh giá đồng thời **forecasting accuracy, streaming memory/latency, adaptation và recovery**. Không chỉ tạo một tập test có drift và báo cáo MAE trung bình.

| Scenario | Câu hỏi nghiên cứu |
|---|---|
| Stationary stream | Model có giữ được baseline quality khi không có drift? |
| Abrupt shift A → B | Model giảm ảnh hưởng state lỗi thời nhanh đến mức nào? |
| Gradual shift | Model có phản ứng vừa đủ, tránh reset liên tục không? |
| Recurring drift A → B → A | Model có tận dụng lại thông tin cũ còn trong state không? |
| Novel regime A → B → C | Có khả năng thích nghi với regime chưa gặp không? |
| Long stable history | Khi nào thông tin dài hạn hữu ích hơn short window? |
| Irrelevant/stale history | Lịch sử dài có làm dự báo xấu đi không? |
| Missingness / noise | State update có ổn định dưới observation corruption không? |
| Unseen sampling rate / seasonality | Generalization ra ngoài training conditions |
| Multivariate / covariates | State budget và forecast quality khi nhiều biến tương tác |

**Synthetic generators đề xuất:** seasonality, autoregressive dynamics, trend, noise, regime shifts, repeated patterns, delayed effects; dùng held-out seeds, regime durations, shift magnitudes, seasonal periods và generator families. Cần có trường hợp short context đủ tốt (negative control) lẫn trường hợp thông tin xa thực sự hữu ích. Tránh benchmark được xây riêng để gate chắc chắn thắng.

**Stream length:** pilot 10^4–10^5 steps; main long-stream evaluation 10^4–10^6 steps nếu thời gian và teacher budget cho phép. Không nhất thiết query teacher tại mỗi observation; forecast refresh stride phải được công bố và áp dụng công bằng.

**Dataset/benchmark release:** ưu tiên configs, source manifests, generation scripts, dataset hashes, chronology splits, provenance, license. Chỉ redistribute dữ liệu thô nếu được phép.

---

## 9. Experimental design và metrics

### 9.1. Baseline hierarchy

| ID | Baseline | Mục đích |
|---|---|---|
| B0 | Last-value / seasonal naive | Sanity check; dữ liệu có thể dễ đến mức không cần neural model |
| B1 | Fixed rolling window / simple statistical predictor | Kiểm tra short context và heuristic |
| B2 | Direct-trained GRU/LSTM matched student | Giá trị của teacher và gate |
| B3 | GRU với heuristic state reset / decay | Có cần learned state control không? |
| B4 | GRU với ordinary output KD | Giá trị của memory supervision vượt ordinary KD |
| B5 | Dual-state GRU không memory loss | Tách lợi ích architecture khỏi objective |
| B6 | Frozen teacher: short / long / adaptive context | Teacher upper/reference và context inertia |
| B7 | TiRex / TiRex-2 / Reverso | So với recurrent/small TSFM hiện tại; chọn theo access |
| B8 | DistilTS / REDNet-style KD | Prior art distillation; tái hiện khi đủ code/details |
| B9 | FSNet / PROCEED / Continuous Evolution Pool | Online/recurring drift; phân biệt state-only vs weight-adaptive |
| B10 | Breaking Context Inertia / adaptive context heuristic | Training-free adaptation |
| B11 | KDAS-style bounded replay | Chỉ cần khi mở rộng continual weight updates |
| P | SelectiveStream | Đề xuất nghiên cứu |

Danh sách đầy đủ là candidate baseline pool, không phải cam kết chạy mọi model trong pilot. Chọn baseline mạnh nhất và có thể reproduce, ghi lý do nếu phải loại. Baselines dùng true drift boundaries là oracle riêng, không dùng làm deployment comparison trực tiếp.

### 9.2. Evaluation protocol

- Chronological split: train → validation → test, giữ ranh giới rõ và tránh overlapping window leakage.
- Cross-dataset split để đánh giá OOD, đồng thời kiểm tra pretraining overlap của teacher nếu tài liệu công khai.
- Predict-before-observe: forecast tại t chỉ dùng thông tin có sẵn đến t; score khi actuals xuất hiện. Nếu dùng online updates, chỉ update bằng targets đã đến và tính update cost.
- State initialization, warm-up, reset policy, context limit, forecast horizon, stride, batch, channel count, device, dtype và seed phải được ghi lại.
- Các baseline matched state budget hoặc report quality-memory Pareto frontier. Không đánh giá bằng parameter count đơn thuần.
- Teacher outputs cache được sinh riêng theo từng split và config; không sử dụng test targets để tune teacher selection hay memory loss.
- Synthetic generator hold-out và real chronological streams; report kết quả tách riêng.

### 9.3. Metrics

| Nhóm | Metric |
|---|---|
| Forecast accuracy | MAE, MSE/RMSE, MASE, sMAPE (chú ý zero denominators) |
| Probabilistic forecasting | Pinball/quantile loss, CRPS nếu output phù hợp, coverage/calibration |
| Drift adaptation | Post-drift MAE/MASE theo horizon, cumulative excess error, recovery time theo threshold định nghĩa trước |
| Recurring drift | Error trong các cửa sổ sau khi regime cũ trở lại; recovery gap so với regime mới và reset baseline |
| Memory | Persistent state bytes/stream, peak host RAM, peak VRAM, total inference memory |
| Speed | Refresh latency (median/p95), forecast latency, throughput, scaling theo stream length |
| Compute | GPU-hours, CU đã tiêu thụ, training budget, teacher inference budget |
| Robustness | OOD performance, missingness, noise, drift magnitude, regime duration, unseen frequency |
| Continual learning (V1) | Forgetting, backward/forward transfer, update cost, replay bytes |

Chọn trước primary forecasting metric và primary drift metric cho mỗi dataset; tránh chọn metric có kết quả tốt nhất sau khi chạy. Report per-dataset, per-regime và aggregate, không chỉ global mean.

### 9.4. Ablation studies

| Biến thể | Câu hỏi |
|---|---|
| No teacher | KD có thật sự cần thiết? |
| Ordinary KD only | Memory supervision có tạo thêm lợi ích? |
| Single state vs fast/slow state | Lợi ích do architecture hay loss? |
| No memory loss | Predictive-utility objective có giúp không? |
| No learned gate / reset heuristic | Gate có vượt cơ chế đơn giản? |
| Different state sizes | Lợi ích có ổn định qua memory budgets? |
| Different teacher context lengths | Khi nào long context hữu ích? |
| Different teacher / shuffled utility target | Hiệu quả có phụ thuộc teacher riêng hoặc chỉ do regularization? |
| No replay / no online update (V1) | Tách state learning khỏi continual weight learning |

**Statistical analysis:** Deep Research đề xuất ít nhất 5 seeds nếu đủ compute, paired bootstrap và confidence intervals/effect size. Với time-series autocorrelation, ưu tiên block bootstrap hoặc resampling theo series/episode thay vì coi từng overlapping forecast window độc lập. Pilot dùng 3 seeds nếu ngân sách cho phép. Báo cáo cả variance và failure cases.

### 9.5. Tiêu chí Go/No-go

Deep Research đưa ra pilot target **5–10% relative error reduction** hoặc cải thiện rõ ràng về OOD/drift robustness so với same-size direct-trained recurrent baseline, với state memory cố định. Đây là mục tiêu sàng lọc, không phải kết quả dự kiến chắc chắn hoặc ngưỡng duy nhất để paper có giá trị.

**Go:** tái hiện được failure mode quan trọng; heuristic reset/window chưa giải quyết tốt cả drift mới và recurring drift; teacher có utility; phương pháp tiềm năng vượt ordinary KD và strong baselines ở cùng budget.

**No-go / pivot:** simple GRU, seasonal predictor, fixed window, reset hoặc existing streaming TSFM giải quyết gần hết bài toán; teacher không cải thiện student; gain chỉ có trên synthetic generator đã thấy; memory/latency trade-off làm phương pháp không thực tế. Khi đó chuyển sang empirical analysis về predictive state sufficiency hoặc chọn formulation khác, không tiếp tục đốt compute chỉ vì đã chọn đề tài.

---

## 10. GPU và ngân sách Colab Pro+

### 10.1. Tài nguyên hiện có và giới hạn

- Google Colab Pro+ là tài nguyên GPU chính; theo thông tin người dùng cung cấp, mức tham chiếu 600 Compute Units (CU).
- Google AI Ultra 5x và hai ChatGPT Plus hỗ trợ coding/research/review, không coi là API credits hoặc GPU credits tự động.
- RTX 4050 Laptop 6GB dùng debug, inference nhỏ và local deployment evaluation.
- Colab runtime có thể ngắt; Pro+ background execution tối đa 24 giờ theo thông tin đã thảo luận, phụ thuộc CU và resource availability.
- Quyền lợi CU từ Google AI và Colab có thể cộng chung nếu cùng tài khoản và đủ điều kiện theo thông tin tra cứu trước; chưa xác minh tài khoản cụ thể, số dư hoặc gói quyền lợi hiện tại.
- Không giả định A100/H100 luôn có sẵn. Không có đảm bảo GPU allocation, CU rate hay 24 giờ chạy liên tục trong mọi tình huống.

Nguồn tham khảo trước: [Colab signup](https://colab.research.google.com/signup?hl=vi), [Colab FAQ](https://research.google.com/colaboratory/faq.html). Giá tham chiếu người dùng cung cấp là khoảng 49,99 USD/tháng tại Mỹ; không sử dụng làm giá thực tế ở Việt Nam nếu chưa kiểm tra billing.

### 10.2. Bảng runtime người dùng cung cấp

| Runtime | VRAM/RAM tiêu biểu theo bảng | CU/giờ giả định | Giờ lý thuyết với 600 CU | Lựa chọn |
|---|---|---:|---:|---|
| CPU / High-RAM | 13–51GB RAM | 0.07–0.14 | ~4,286–8,571 | Preprocessing, synthetic generators, CPU eval; không phải phiên chạy liên tục |
| T4 | 15GB hiển thị, 16GB danh định | 1.1–1.7 | ~353–545 | Debug và baseline nhỏ |
| L4 | 22.5GB hiển thị, 24GB danh định | 1.5–1.8 | ~333–400 | **GPU chính** |
| A100 40GB | 40GB | 5.3–7.0 | ~86–113 | Cache teacher/batch lớn nếu cost-effective |
| A100 80GB | 80GB | 7.0–9.5 | ~63–86 | Chưa cần cho V0 |
| G4 / RTX PRO 6000 | 96GB theo bảng người dùng | 8.7–11.0 | ~55–69 | Chưa cần; availability chưa xác minh |
| H100 | 80GB | 15.0–18.0+ | ~33–40 hoặc ít hơn | Chưa cần; availability chưa xác minh |

Công thức: `estimated_hours = available_CU / observed_CU_per_hour`. Các số giờ đã tính lại và làm tròn; không phải báo giá chính thức, không đảm bảo quota liên tục. CPU hours lớn hơn thời lượng một tháng chỉ là phép chia CU, không phải thực tế có thể chạy một runtime nhiều tháng.

### 10.3. Quyết định GPU

**L4 là mặc định.** 24GB VRAM danh định, có BF16, phù hợp teacher inference, student training và repeated ablation. T4 fallback cho các model nhỏ và debug (FP16/FP32 tùy kernel). A100 40GB chỉ khi đo thực tế cho thấy tốc độ xử lý trên mỗi CU tốt hơn L4 hoặc cần VRAM. H100/G4/A100 80GB chưa có lý do với model mục tiêu 10–50M.

Chọn runtime dựa trên **throughput/CU**, không chỉ GPU-hours. Ví dụ, A100 chỉ đáng dùng nếu tốc độ tăng đủ bù mức CU/giờ cao hơn. Đo một workload ngắn, cùng batch/dtype/sequence length; nếu batch khác, ghi rõ quality và throughput.

### 10.4. Budget 600 CU (phương án đã thảo luận)

| Công việc | CU | % | GPU-hours trên L4 (1.5–1.8 CU/h) |
|---|---:|---:|---:|
| Pilot & baseline | 50 | 8.3% | 27.8–33.3 |
| Teacher inference & dataset caching | 100 | 16.7% | 55.6–66.7 |
| Student model training | 200 | 33.3% | 111.1–133.3 |
| Ablation studies | 100 | 16.7% | 55.6–66.7 |
| OOD & robustness evaluation | 75 | 12.5% | 41.7–50.0 |
| Dự phòng | 75 | 12.5% | 41.7–50.0 |
| **Tổng** | **600** | **100%** | **333.3–400.0** |

50 CU là **trần chi phí pilot**, không bắt buộc tiêu hết. Deep Research ước tính pilot training chính 6–12 GPU-hours; budget 50 CU cho phép thêm baseline, cache, debugging và profiling. Ước tính 4–30 GPU-hours cho một quy mô StreamDistill ban đầu sau teacher caching là dự toán sơ bộ, không phải thời lượng đầy đủ của paper (nhiều seeds, ablation, benchmark và reproduction sẽ tăng tổng chi phí). Không mặc định có 600 CU mới mỗi tháng trong toàn bộ 90 ngày; kiểm tra chu kỳ thanh toán, số dư và expiry thực tế.

### 10.5. Tối ưu Colab workflow

- Chạy data preprocessing và synthetic generation trên CPU/local khi hợp lý; không giữ GPU idle.
- Pilot nhỏ trước, cache teacher outputs một lần, tái dùng cho nhiều student seeds/ablation.
- Lưu checkpoints, run configs, metrics và manifests ra persistent storage; lưu cache trên disk phù hợp dung lượng/quota.
- Mỗi runtime dùng notebook/script resume được. Không phụ thuộc vào `/content` tạm thời để lưu kết quả duy nhất.
- Record GPU name, VRAM, CUDA/PyTorch, batch size, dtype, runtime duration, CU balance trước/sau và throughput.
- Profile bottlenecks (GPU/CPU/I/O) trước khi nâng runtime. Tiết kiệm compute nếu teacher batching/cache hiệu quả hơn thay vì train model lớn hơn không cần thiết.

---

## 11. Pilot 7 ngày

### 11.1. Mục đích

Không phải tạo paper hoàn chỉnh trong một tuần. Mục đích là kiểm chứng gap, khả năng tái hiện prior art, teacher utility, dữ liệu và feasibility, trước khi dành 3 tháng.

| Ngày | Việc cần làm | Deliverable |
|---|---|---|
| 1 | Đọc P01–P05; kiểm tra checkpoint/API TiRex-2; setup Chronos-2, TiRex, Reverso nếu khả thi; tải 2 datasets | Environment manifest; model smoke tests; blockers log |
| 2 | Implement evaluator chronological; seasonal/last-value, window, direct GRU | Baseline table, no-leakage tests, metrics/profiler |
| 3 | So sánh teacher context 128/512/2048 (hoặc giới hạn phù hợp); cache teacher forecasts | Error vs context length; cache manifest |
| 4 | Tạo synthetic abrupt/gradual/recurring drift và control stationary streams | Drift generator, split, visualization |
| 5 | So sánh full state, reset/decay state, sliding window và recurrent baseline | Error curves quanh drift, memory/latency curves |
| 6 | Train cùng student với direct supervision và ordinary KD; thử utility supervision tối giản nếu baseline đã ổn | Checkpoints, losses, paired comparisons |
| 7 | Đánh giá 3 seeds nếu đủ compute, long streams 10^4–10^5 steps, held-out regimes; review prior art | Pilot report, Go/No-go, scope paper cập nhật |

### 11.2. Ba điều kiện phải kiểm chứng

1. **Problem exists:** Recurrent models có failure mode do stale state hoặc mất thông tin hữu ích dưới drift không?
2. **Heuristic insufficient:** Reset/sliding window và current baselines có trade-off đáng kể giữa thích nghi mới và phục hồi regime cũ không?
3. **Training justified:** Teacher-guided training có lợi ích thực nghiệm vượt same-size direct training và ordinary KD không?

### 11.3. Bảng pilot report (chưa có dữ liệu)

| Experiment | Data/split | Model/config | Seed | Primary error | Post-drift error | Recovery steps | State bytes | p95 latency | CU | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Direct GRU | TBD | TBD | TBD | — | — | — | — | — | — | Not run |
| Ordinary KD | TBD | TBD | TBD | — | — | — | — | — | — | Not run |
| Heuristic reset | TBD | TBD | TBD | — | — | — | — | — | — | Not run |
| Recurrent TSFM | TBD | TBD | TBD | — | — | — | — | — | — | Not run |
| Selective supervision | TBD | TBD | TBD | — | — | — | — | — | — | Not run |

Không điền giả số liệu để minh họa như thể benchmark đã chạy. Nếu pilot chỉ hoàn thành baselines, báo cáo trung thực và chưa mở rộng training.

---

## 12. Roadmap 90 ngày

Roadmap gốc từ Deep Research đã được điều chỉnh để ưu tiên SelectiveStream V0, không ép continual weight updates ngay.

| Giai đoạn | Công việc | Exit criteria |
|---|---|---|
| Tuần 1–2 | Literature audit sâu + pilot + reproduce streaming bottleneck | Có evidence failure mode và baseline khả thi; Go/No-go |
| Tuần 3–4 | Xây StreamLongBench: real/synthetic streams, hold-outs, masks, drift protocols | Freeze evaluation protocol trước main method development |
| Tuần 5–6 | Direct recurrent, ordinary KD, REDNet-inspired, TiRex/streaming comparisons | Teacher utility và baseline quality được kiểm chứng |
| Tuần 7–8 | Core method: predictive-utility supervision, selective gate, fast/slow state | Trained checkpoints, matched-budget comparisons, initial ablations |
| Tuần 9 | Robustness và recurring drift; chỉ thử bounded continual adaptation nếu V0 đã có kết quả | Quyết định có giữ V1 hay loại khỏi paper |
| Tuần 10 | OOD, long-stream scaling, CPU/laptop profiling, multivariate nếu phù hợp | Quality–memory–latency trade-off, runtime logs |
| Tuần 11 | Ablations, multiple seeds, failure analysis, statistical analysis | Reproducible tables/plots, negative results được giải thích |
| Tuần 12–13 | Viết manuscript, release code/checkpoints/benchmark và demo | Paper draft, GitHub/HF artifacts, documentation |

**Milestone ưu tiên:** tháng đầu xác minh problem và setup khoa học; tháng thứ hai train core method; tháng thứ ba evaluation/release. Không cam kết có publishable method trước khi kết quả thực nghiệm. Venue/workshop chưa chọn và deadlines cần tra cứu riêng.

---

## 13. Research-to-product

### 13.1. Working product concept

**SelectiveStream — Real-time AI Forecasting Engine**

Một service chạy local, nhận luồng dữ liệu từ CSV replay, MQTT hoặc nguồn Prometheus-like, duy trì per-stream state và tạo forecasts qua API/dashboard. Có thể chạy offline mà không gọi teacher hoặc frontier model API.

```mermaid
flowchart LR
    A[CSV replay / sensor / monitoring stream] --> B[Ingestion and normalization]
    B --> C[Per-stream state manager]
    C --> D[SelectiveStream checkpoint]
    D --> E[Forecast API]
    D --> C
    E --> F[Monitoring dashboard]
    E --> G[Optional alert policy]
```

MVP nên tập trung vào một use case và streaming replay có ground truth. Dashboard hiển thị observed values, forecast horizon, error khi ground truth đến, state memory, latency, regime events (chỉ khi có label hoặc detector hợp lệ). Không gắn nhãn drift detection như capability đã có nếu model chỉ forecasting.

**Thông số demo từng nêu:** 1,000,000 observations, 64 KiB per-stream state, local/offline inference. Đây là target minh họa, chưa phải kết quả đo và không bao gồm weights/runtime overhead. Chỉ công bố số thật từ profiler.

### 13.2. Output công khai

| Artifact | Nội dung |
|---|---|
| Research paper | Problem, evidence, prior art, method, experiments, ablation, limitations |
| HF model | Student checkpoint, model card, inference examples, license |
| HF dataset / GitHub data recipes | StreamLongBench generator, splits, metadata, reproducibility, license |
| GitHub | Training, baselines, teacher cache, evaluator, profiler, tests, configs |
| Demo | Local streaming forecasting/monitoring, comparison modes |
| Experiment report | Compute budget, results, unsuccessful hypotheses, environment manifests |

### 13.3. Giá trị thực tế cần chứng minh

- Dự báo chất lượng tốt trong giới hạn memory và latency rõ ràng.
- Khả năng phản ứng với dữ liệu thay đổi mà không cần gọi model lớn mỗi observation.
- Chạy local trên phần cứng phổ thông; khả năng triển khai edge là mục tiêu, cần benchmark thật.
- Chi phí inference trên mỗi stream có thể dự đoán khi lịch sử tăng.
- Chứng minh lợi ích đối với user/workflow thật trước khi tuyên bố hiệu quả production, giảm downtime hoặc tiết kiệm chi phí.

---

## 14. Adversarial review và rủi ro

| Reviewer objection / risk | Cách xử lý |
|---|---|
| "TiRex-2 đã làm constant-memory streaming." | Đồng ý. So sánh trực tiếp, không claim constant memory là novelty. Tập trung state utility under drift. |
| "REDNet và DistilTS đã distill TSFM." | Cần chứng minh memory supervision vượt standard KD và prior KD baselines. |
| "FSNet đã dùng fast/slow adaptation." | Không claim dual state mới; tách architecture và objective bằng ablation. |
| "Continuous Evolution Pool đã xử lý recurring drift." | Reproduce/compare theo protocol và budget, xác định khác biệt state-only vs weight adaptation. |
| "KDAS đã kết hợp KD và bounded replay." | Phân biệt fixed persistent inference state với replay budget; nếu dùng replay, so sánh toàn bộ memory/update cost. |
| "Breaking Context Inertia đã xử lý stale history." | So sánh adaptive context training-free, test liệu learned state có lợi hơn heuristic. |
| "Teacher không tốt hơn direct student." | Đo teacher utility trước; pivot/stop nếu KD không có giá trị. |
| "Gate chỉ là GRU update gate đổi tên." | Learned objective phải khác, có matched-architecture ablation và control. |
| "Model dự báo hoàn hảo khi drift chưa xảy ra?" | Không claim; causal observation protocol và oracle baselines tách riêng. |
| "Synthetic streams được thiết kế để phương pháp thắng." | Negative controls, held-out generator families, real chronological shifts, strong baselines. |
| "Kết quả do data leakage." | Time splits, predict-before-observe, no future labels, versioned cache, kiểm tra overlapping windows/pretraining overlap. |
| "Model nhớ được vô hạn regime với fixed state?" | Không thể đảm bảo; report capacity limits, failure cases và number of distinct regimes. |
| "TiRex-2 incremental implementation không có." | Xác minh repo/API; nếu không reproduce được thì ghi giới hạn, không tạo claim vượt native streaming. |
| "Colab allocation không ổn định." | Cache, checkpoints, resume, runtime fallback; không phụ thuộc A100/H100. |
| "Method chỉ thắng trong một metric." | Predefine primary metrics, report multi-objective trade-off, uncertainty và OOD. |

### 14.1. Evidence status

- **Có cơ sở từ prior audit:** nhiều thành phần riêng lẻ đã có công trình gần, do đó formulation ban đầu có novelty risk cao.
- **Suy luận hợp lý nhưng chưa xác minh đầy đủ:** khoảng trống về teacher-guided predictive utility của lịch sử trong fixed persistent state dưới drift.
- **Giả thuyết chưa kiểm chứng:** SelectiveStream sẽ thích nghi nhanh hơn, dự báo tốt hơn, hoặc giữ được thông tin có ích hơn baseline.
- **Engineering estimates:** kích thước model, CU, GPU-hours, memory budget, timeline.
- **Chưa thực hiện:** training, dataset creation, benchmark runs, user validation, independent full-text verification.

### 14.2. Pivot options

Nếu gap về learned gate bị prior art phủ kín, cân nhắc chuyển sang *Predictive State Sufficiency*: nghiên cứu có kiểm soát về độ dài lịch sử, thông tin dự báo, context inertia, capacity và trade-off trong nonstationary streams. Nếu teacher KD thất bại, nghiên cứu negative result có thể có giá trị nếu chỉ ra khi nào/ vì sao knowledge không được chuyển vào state, nhưng không mặc định một negative result sẽ đủ đóng góp.

---

## 15. Checklist triển khai và reproducibility

### 15.1. Cấu trúc repository đề xuất (chưa tạo)

```text
selectivestream/
├── README.md
├── RESEARCH.md
├── pyproject.toml
├── configs/
│   ├── datasets/
│   ├── models/
│   ├── experiments/
│   └── evaluation/
├── notebooks/
│   ├── 01_environment_smoke_test.ipynb
│   ├── 02_data_and_streams.ipynb
│   ├── 03_teacher_context_audit.ipynb
│   ├── 04_baselines.ipynb
│   ├── 05_student_distillation.ipynb
│   └── 06_pilot_report.ipynb
├── src/selectivestream/
│   ├── data/
│   ├── models/
│   ├── teachers/
│   ├── losses/
│   ├── streaming/
│   ├── training/
│   └── evaluation/
├── scripts/
│   ├── cache_teacher.py
│   ├── train.py
│   ├── evaluate.py
│   └── profile.py
├── tests/
├── benchmarks/streamlongbench/
├── experiments/
├── docs/
├── demo/
└── paper/
```

Không commit dữ liệu lớn, private logs, API secrets, raw cache hoặc model weights không được phép redistribute. Có thể dùng Git LFS/HF Hub hoặc persistent storage cho artifact lớn sau khi kiểm tra license.

### 15.2. Checklist trước khi train chính thức

- [ ] Đọc full text P01–P10, xác minh publication details, repo và checkpoint access.
- [ ] Audit backward/forward citations, đặc biệt history utility, recurrent state distillation và recurring drift.
- [ ] Chốt research question có falsifiable hypothesis; ghi prior art overlap và scope.
- [ ] Kiểm tra TiRex-2 native streaming reproducibility.
- [ ] Kiểm tra Colab CU balance, GPU runtime, storage và checkpoint resume.
- [ ] Tải 2 datasets pilot, ghi license/source/version.
- [ ] Tạo chronological split và tests chống leakage.
- [ ] Hoàn thiện synthetic stream scenarios, held-out generator parameters và negative controls.
- [ ] Chạy seasonal/last-value, window, direct GRU và teacher context baseline.
- [ ] Đo memory, latency và post-drift behavior; xác định failure mode có thật.
- [ ] Cache teacher outputs với version/hash và split manifest.
- [ ] So sánh direct training vs ordinary KD trước khi xây method phức tạp.
- [ ] Chốt Go/No-go bằng pilot report.

### 15.3. Checklist main experiments

- [ ] Freeze primary metrics và evaluation protocol.
- [ ] Match model/state/compute budgets hoặc report Pareto comparison.
- [ ] Implement memory supervision và controls.
- [ ] Chạy ablation, multiple seeds và held-out datasets/regimes.
- [ ] Đo persistent state, total memory, p95 latency, throughput và CU.
- [ ] Report failure cases, statistical uncertainty và limitations.
- [ ] Lưu exact configs, git commit, environment, seeds, dataset/checkpoint hashes.
- [ ] Reproduce bảng paper từ run logs bằng scripts; tránh manual copy gây sai attribution.
- [ ] Review mọi numerical claim so với experiment artifacts.
- [ ] Viết model/dataset cards và kiểm tra licenses.
- [ ] Release chỉ các artifacts đã kiểm chứng.

### 15.4. Research log template

```markdown
# Run <ID>
- Date:
- Research question / hypothesis:
- Git commit / environment:
- GPU / dtype / CU before-after:
- Dataset / split / hash:
- Teacher / version / cache config:
- Student / params / state bytes:
- Forecast horizon / context / stride:
- Losses / optimizer / seed / train budget:
- Results (linked log paths):
- Deviations / failures:
- Interpretation (not a result):
- Next decision:
```

---

## 16. Kết luận và decision log

| Quyết định | Nội dung | Trạng thái |
|---|---|---|
| D01 | Chọn hướng Streaming Time-Series Foundation Models | Người dùng đã quyết định thực hiện |
| D02 | Refine StreamDistill thành SelectiveStream để tập trung selective predictive state | Formulation làm việc từ cuộc trao đổi |
| D03 | NVIDIA L4 là runtime chính; RTX 4050/T4 cho debug, A100 tùy hiệu quả/CU | Khuyến nghị; chưa benchmark thực tế |
| D04 | Chronos-2 frozen teacher, direct GRU trước, sau đó selective-state student | Khuyến nghị pilot; có thể đổi theo availability/evidence |
| D05 | V0 inference weights cố định; online weight learning là tùy chọn sau | Khuyến nghị để isolate contribution |
| D06 | Pilot giới hạn 50 CU trước main training | Budget đề xuất |
| D07 | StreamLongBench, GitHub, HF, paper và demo | Deliverables mục tiêu; chưa tạo |
| D08 | Chưa claim absolute novelty hoặc kết quả cải thiện | Bắt buộc giữ đến khi có đủ bằng chứng |

**Điểm đặc biệt kỳ vọng không phải là dự báo một con số tốt hơn đơn thuần.** Đây là nghiên cứu về cách một model học cách điều chỉnh bộ nhớ dự báo của chính nó trong một luồng dữ liệu thay đổi, và về liệu tín hiệu từ teacher có thực sự giúp model nhỏ quản lý state hiệu quả hơn các cơ chế thông thường hay không.

**Hành động tiếp theo:** đọc các paper P01–P10, kiểm tra TiRex-2 và Chronos-2, sau đó xây evaluator + baselines trên L4 và chạy pilot 7 ngày. Chỉ đầu tư phần lớn 600 CU sau khi có kết quả Go.

### Nguồn và phạm vi tổng hợp

- Báo cáo Deep Research: *Cơ hội nghiên cứu AI cuối 2026–2027 cho một independent AI Researcher với compute hạn chế*, 25/11/2026. Nguồn của xếp hạng 52 ý tưởng, StreamDistill proposal, feasibility, pilot, roadmap và các prior art ban đầu.
- Yêu cầu Deep Research gốc: `Pasted text(20261125-141351).txt` — research problem-first, novelty audit, training, product, compute feasibility, anti-hallucination.
- Literature Audit: StreamDistill, cập nhật 25/11/2026 trong cuộc trao đổi — nguồn của các nhóm paper, model/dataset links, refined formulation SelectiveStream và novelty risks.
- Trao đổi tiếp theo về lựa chọn GPU, learned state gate, loss function, budget 600 CU và demo product — nguồn của scope V0 và kiến trúc sơ bộ.
- Bảng GPU/CU người dùng cung cấp — nguồn của rate assumptions; giờ GPU được tính lại bằng phép chia CU/rate.
- Phần formalization state transition, utility score minh họa, repository layout, protocol controls, checklist và mẫu log là đề xuất bổ sung để tổ chức công việc; không phải kết quả đã có từ các paper.

Các liên kết trong phần 4 và 8 là danh mục tham khảo trực tiếp được ghi nhận từ audit trước. Cần đối chiếu tiêu đề đầy đủ, tác giả, DOI/arXiv ID, phiên bản, publication venue và methods trên nguồn gốc trước khi tạo BibTeX chính thức. Không có nguồn mới được xác minh trong lần tổng hợp này.
