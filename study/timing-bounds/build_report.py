"""Build the development technical report from saved simulation and decision records."""

import argparse
import csv
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = A4
LEFT, RIGHT = 51, 51
CONTENT = WIDTH - LEFT - RIGHT
INK = colors.HexColor("#152B33")
TEAL = colors.HexColor("#00675E")
GRAY = colors.HexColor("#475B60")
LINE = colors.HexColor("#C4D0CC")
FAINT = colors.HexColor("#EEF5F2")
LABELS = {"placements": "Shared placements", "enumeration": "Ordered enumeration",
          "event_smt": "Event-order SMT", "timing_rules_smt": "Timing rules + SMT"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class Page:
    def __init__(self, doc, number):
        self.doc = doc
        self.y = HEIGHT - 79
        doc.setStrokeColor(TEAL)
        doc.setLineWidth(1.5)
        doc.line(LEFT, HEIGHT - 49, WIDTH - RIGHT, HEIGHT - 49)
        doc.setFillColor(GRAY)
        doc.setFont("Helvetica-Bold", 8.8)
        doc.drawString(LEFT, HEIGHT - 42, "SERVERLESS REPLAY")
        doc.drawRightString(WIDTH - RIGHT, HEIGHT - 42, "Technical report  /  3 December 2026")
        doc.setStrokeColor(LINE)
        doc.setLineWidth(.5)
        doc.line(LEFT, 47, WIDTH-RIGHT, 47)
        doc.setFont("Helvetica", 8.8)
        doc.drawString(LEFT, 32, "Arrival timing and RUM")
        doc.drawRightString(WIDTH-RIGHT, 32, str(number))

    def text(self, content, size=10.7, font="Helvetica", color=INK, gap=10):
        style = ParagraphStyle("text", fontName=font, fontSize=size, leading=size*1.36, textColor=color)
        item = Paragraph(content, style)
        _, height = item.wrap(CONTENT, 1000)
        self.y -= height
        item.drawOn(self.doc, LEFT, self.y)
        self.y -= gap

    def heading(self, title):
        self.text(title, size=16, font="Helvetica-Bold", color=TEAL, gap=6)

    def title(self, title):
        self.text(title, size=26, font="Times-Bold", gap=12)

    def table(self, data, widths):
        grid = Table(data, colWidths=[x*CONTENT for x in widths], hAlign="LEFT", repeatRows=1)
        grid.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), FAINT), ("TEXTCOLOR", (0,0), (-1,-1), INK),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
            ("FONTSIZE", (0,0), (-1,-1), 9.4), ("LEADING", (0,0), (-1,-1), 13),
            ("ALIGN", (1,0), (-1,-1), "RIGHT"), ("LEFTPADDING", (0,0), (-1,-1), 6),
            ("RIGHTPADDING", (0,0), (-1,-1), 6), ("TOPPADDING", (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5), ("LINEBELOW", (0,0), (-1,-1), .35, LINE)
        ]))
        _, height = grid.wrap(CONTENT, 1000)
        self.y -= height
        grid.drawOn(self.doc, LEFT, self.y)
        self.y -= 12

    def finish(self):
        if self.y < 55:
            raise ValueError("Page content encroaches on footer")
        self.doc.showPage()


def load_dev(directory):
    decision = read(directory / "decision.json")
    with (directory / "dev.tsv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for key, summary in decision["methods"].items():
        subset = [r for r in rows if r["method"] == key]
        if (len(subset) != decision["cases"]
                or len({r["name"] for r in subset}) != len(subset)
                or sum(r["status"] == "above" for r in subset) != summary["above"]
                or sum(r["status"] == "within" for r in subset) != summary["within"]):
            raise ValueError(f"Inconsistent per-case outcomes for {key}")
    return decision


def build(root, out):
    oracle = read(root/"pilot/oracle-results.json")
    process = read(root/"pilot/oracle-profile.json")
    controls = oracle["cases"]
    denom = oracle["denominator"]
    by_name = {r["case"]["name"]:r for r in controls}
    decision = load_dev(root/"dev")
    baseline = decision["baseline"]
    cases = decision["cases"]
    methods = decision["methods"]
    proposed = methods["timing_rules_smt"]
    gain = 100*decision["absolute_coverage_gain"]
    doc = canvas.Canvas(str(out), pagesize=A4, invariant=1)
    doc.setTitle("How much can within-minute arrivals change simulated RUM?")
    doc.setSubject("Fixed-action FeMux replay on synthetic development workloads")

    p = Page(doc, 1)
    p.title("How much can within-minute arrivals change simulated RUM?")
    p.text("Synthetic development study with fixed replica targets", 13, color=GRAY)
    p.text(f"The timing rules plus a solver resolved <b>{proposed['resolved']} of {cases}</b> cases. "
           f"The strongest comparator, {LABELS[baseline]}, resolved <b>{methods[baseline]['resolved']} of {cases}</b>. "
           f"The difference was <b>{gain:+.2f} percentage points</b>.", size=13)
    if decision["numerical_gate"]:
        p.text("The numerical development criteria support a separate frozen evaluation on fresh synthetic cases. "
               "All coverage estimates in this report are development results.")
    else:
        p.text("The prespecified development rule closes this branch. It required a gain of at least 15 percentage "
               "points and an improvement in at least two families with interacting requests. "
               "The separate 192-case evaluation was conditional on passing that rule.")
    p.heading("The quantity being bounded")
    p.text("Minute counts hide the times at which requests arrive. We fix the order and duration of requests in "
           "each minute and the policy's entire replica-target sequence. Each feasible placement puts those "
           "requests at ordered integer milliseconds in their original minutes. Ties are permitted. "
           "The reference spaces arrivals evenly at interval midpoints.")
    p.text("<b>E</b> is the largest absolute difference in RUM between a feasible placement and the reference. "
           "The threshold is 10% of the larger of reference RUM and 1 RUM. An upper bound within this threshold "
           "certifies all placements. A feasible schedule exceeding it establishes a violation. "
           "Cases with neither result remain in the denominator.")
    p.heading("Two exact controls")
    table = [["One request in one minute", "Reference RUM", "Maximum error E", "Decision"]]
    for key, label in (("cold_single_all_ms","Reactive, 1,000 ms service"),("reserved_single_all_ms","Reserved, 1 ms service")):
        row = by_name[key]
        table.append([label, f"{row['midpoint_score']/denom:.4f}", f"{row['max_abs_error']/denom:.4f}",
                      "Within" if row["within"] else "Above"])
    p.table(table, (.38,.22,.23,.17))
    p.text("Each row covers all 60,000 millisecond offsets. Both pools start empty, have one pod of capacity "
           "and use an 808 ms startup. Moving the reactive request changes the idle time before the minute ends. "
           "With the full-minute reservation and 1 ms of service, the waste stays constant.")
    p.finish()

    p = Page(doc, 2)
    p.title("Coverage under the same time budget")
    p.text("The development generator produces sparse arrivals, regular arrivals, bursts and a change of regime "
           "with work near the horizon. Each family contributes two replicates with four variants. Target "
           "sequences include zero, full reserve, a one-pod reserve and a varying target. A method has one local "
           "CPU worker and 20 seconds per case. The ranking uses the fraction with a certified threshold decision.")
    comparison = [["Method","Within","Above","Unknown","p50 time (s)"]]
    for method in LABELS:
        m = methods[method]
        comparison.append([LABELS[method], str(m["within"]), str(m["above"]),
                           str(cases-m["resolved"]), f"{m['p50_wall_s']:.4f}"])
    p.table(comparison, (.37,.14,.13,.16,.20))
    p.text("Every method receives the same deterministic placement panel, including seeded random schedules. "
           "Enumeration traverses ordered milliseconds. The generic solver (Z3) explores feasible event-order "
           "regions and checks the threshold on each region. The proposed method first tries replay-specific "
           "bounds and falls back to the same solver. The exact comparators can use a fully reserved FIFO endpoint rule.")
    p.heading("Resolved cases by workload family")
    families = [("sparse","Sparse"),("regular","Regular"),("burst","Burst"),("change_drain","Change / drain")]
    rows = [["Family", "Cases", "Strongest comparator", "Timing rules + SMT"]]
    with (root/"dev/dev.tsv").open(encoding="utf-8-sig", newline="") as f:
        candidate_rows = [r for r in csv.DictReader(f, delimiter="\t") if r["method"]=="timing_rules_smt"]
    for key, label in families:
        rows.append([label, str(sum(r["family"]==key for r in candidate_rows)),
                     str(methods[baseline]["by_family"][key]), str(proposed["by_family"][key])])
    p.table(rows, (.26,.12,.31,.31))
    p.text(f"The full development comparison used {decision['cpu_s']:.2f} process CPU seconds and "
           f"{decision['elapsed_s']:.2f} wall seconds. Times describe this run. The matched per-case rows, "
           "attainable schedules, integer bounds and resource measurements are available in <i>dev/dev.tsv</i>.")
    p.finish()

    p = Page(doc, 3)
    p.title("Verification, prior work and scope")
    p.heading("Independent accounting of simulated cost")
    p.text(f"Across {len(controls)} oracle cases we enumerated {sum(r['count'] for r in controls):,} placements. "
           "On every placement an independently written pod-lifetime simulator checked cold starts and wasted "
           "pod-milliseconds against the fixed FeMux replay engine. Seven multi-event or boundary controls use "
           "explicit finite grids, with ties, capacity saturation, work carried across a tick, the terminal "
           "drain and an empty workload. Their extrema apply to the grids in the released results.")
    p.text(f"The oracle took {process['process_cpu_seconds']:.2f} process CPU seconds. At 1,000 MB per pod, "
           "RUM is 0.808 times the reactive cold-start count plus wasted pod-milliseconds divided by 99,690. "
           "Comparisons use integer arithmetic for boundary ties. Action-triggered starts incur startup waste.")
    p.heading("What the certificates use")
    p.text("Fixed targets let the rules exploit fully reserved FIFO service, isolated reactive batches, "
           "pending startups and cases with at most two requests. For one or two arrivals, event-order "
           "boundaries split the integer domain into regions on which the cost is affine. "
           "The candidate checks feasible vertices subject to its work limit. Its general upper bound uses "
           "the pod cap, horizon, maximum post-horizon startup waste and at most one reactive start per request.")
    p.heading("Prior work and interpretation")
    p.text("QuASI (NSDI 2025) already computes bounds over queue traces consistent with coarse packet counts and "
           "uses an exact SMT layer. FaaSRail (HPDC 2024) implements sub-minute serverless workload reconstruction. "
           "Classical FIFO monotonicity and priced timed automata provide precedents for computing extrema. "
           "The present empirical comparison concerns the cost semantics and fixed-action cases of this replay.")
    p.text("The workloads provide ordered service durations and replica targets, information that a plain minute "
           "count does not contain. The results describe simulated RUM. Production costs, frequency of workloads "
           "with high error and the behavior of controllers reacting to within-minute observations lie outside this design.")
    p.text('<a href="https://www.usenix.org/system/files/nsdi25-raghunathan.pdf" color="#00675E"><u>QuASI, sections 4 and 7</u></a>    '
           '<a href="https://www.cslab.ece.ntua.gr/~knikas/files/papers/2024-hpdc-faasrail.pdf" color="#00675E"><u>FaaSRail, section 3</u></a>    '
           '<a href="https://uppaal.org/texts/bfhlprv-hscc01.pdf" color="#00675E"><u>Priced timed automata</u></a>', 9.5)
    p.finish()
    p = Page(doc, 4)
    p.title("What the earlier FeMux pilot established")
    p.text("The earlier Azure studies compared two policies. The new synthetic study holds a policy's actions fixed and bounds the error in its score. A change in one policy's score can leave the ordering of the two policies intact.")
    p.heading("Two development windows")
    p.text("On the earlier 12-app Azure 2019 development sample, the 60-minute quantile cost 14.86% more than the five-arm FeMux port. A separate pilot on Azure 2021 used two six-hour windows with 45,366 invocation records across 42 applications. At each startup setting (808 ms and 5,000 ms), zero of the four comparisons against the inferred schedule reversed the aggregate ranking.")
    p.text("On day 2 with 808 ms startup, FeMux cost 7,031.75 RUM under inferred arrival times and 18,609.32 under simultaneous arrivals. The 60-minute quantile still cost less under both schedules. The archived inputs and the historical replay context are indexed in <i>legacy-index.md</i>.")
    p.heading("A rank reversal with one request")
    scores = read(root/"evidence/d02/femux-pilot/witness.json")["scores"]
    p.text(f"The saved example fixes a 1 s request and both policies' targets. With arrival at second 1, the quantile wins by {abs(scores['inferred']['delta_rum']):.6f} RUM. Moving the request to second 30 reduces FeMux idle time by 29 pod-seconds and FeMux wins by {scores['uniform']['delta_rum']:.6f} RUM. This construction establishes that a reversal is possible. Its frequency in production remains unknown.")
    p.heading("Development decision and replay")
    p.text(f"Only {cases-methods[baseline]['resolved']} of the {cases} new synthetic cases remained unresolved by event-order SMT. Even a method resolving every case could gain at most {100*(cases-methods[baseline]['resolved'])/cases:.3f} percentage points on this frame. The observed gain was {gain:.0f} points.")
    attempt = read(root/"execution-receipt.json")["interrupted_attempt"]
    p.text(f"An interrupted run saved {attempt['archived_rows']} method-case records. A full restart used identical cases and repeated all {attempt['matching_status_on_completed_run']} available decisions. The comparison uses the complete run alone. The archive includes the input freeze, both attempts and commands for an independent CPU replay.")
    p.finish()
    doc.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(HERE, args.output)
