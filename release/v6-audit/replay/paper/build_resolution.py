"""Build all new study tables and the transfer figure from the audited CPU snapshot."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[1]
paper = root/"paper"
run = root/"results/resolution"
d = json.loads((run/"metrics.json").read_bytes())["cells"]
q = json.loads((run/"policies.json").read_bytes())
labels = ["Continuous", "Two-point", "Large 25\\%", "Large 60\\%", "Large 75\\%", "Center +0.15", "Novel width 4"]
methods = {"sign":"Sign", "two":"Two levels", "clip":"Clipping", "fixed":"Fixed bit"}
def write(name, lines):
    (paper/name).write_text("\n".join(lines)+"\n",encoding="utf8",newline="\n")


def bounds(x, digits=4):
    return rf"\([{x['lower']:+.{digits}f}, {x['upper']:+.{digits}f}]\)"


def row(fields):
    return " & ".join(fields)+r" \\"


def table(spec, head, body, caption, name):
    return [r"\begin{table}[htbp]\centering\small",r"\setlength{\tabcolsep}{4.2pt}",
            rf"\begin{{tabular}}{{{spec}}}\toprule",row(head),r"\midrule",*body,
            r"\bottomrule\end{tabular}",rf"\caption{{{caption}}}\label{{tab:{name}}}",r"\end{table}"]


m = d["85"]
if not m["joint"] or not m["size_reference"]:
    raise ValueError("Revisit conclusions")
delta = m["clip_minus"]["two"]
ratio = 100*(1-m["methods"]["clip"]["aba"]/m["methods"]["two"]["aba"])
summary = [
    r"On a simulated two-point distribution, a two-level correction captured the gain over a sign rule. "
    rf"With magnitudes uniform on \([0,1.5]\), clipping reduced return MAE by {ratio:.1f}\% relative to a calibrated "
    rf"two-level rule on \(65\,536\) fresh pairs. The 90\% interval for the difference in mean novel-load "
    rf"error was {bounds(m['tost']['interval90'],5)}, inside the prespecified \(\pm0.005\) margin. "
    r"Corrections at the clipping cap incurred much higher novel-load costs than smaller corrections. "
    r"At 75\% large loads the estimated cost exceeded the budget, with uncertainty spanning the limit."
]
write("resolution-abstract.tex",summary)
rows = []
for cell in ["85","86"]:
    for key,stats in d[cell]["methods"].items():
        h = stats["harm"]
        rows.append(row([labels[int(cell)-85] if key=="anchor" else "", methods.get(key,"Anchor"),
                         f"{stats['aba']:.5f}",f"{stats['abc']:.5f}",f"{h['mean']:.5f}" if key!="anchor" else "---",
                         bounds(h) if key!="anchor" else "---"]))
    if cell=="85":
        rows.append(r"\midrule")
reference = table("llrrrr",["Magnitude","Rule","ABA MAE","ABC MAE","ABC harm","95\\% CI for harm"],rows,
    r"Independent evaluations with \(65\,536\) pairs each. Harm is the excess over the maintenance anchor. "
    r"The fixed bit uses the two noiseless steps specified before this study. Only the continuous clipping "
    r"versus fitted two-level contrast is confirmatory in this study.","main")
tost=m["tost"]
reference.extend([
    rf"Clipping reduced ABA MAE by {ratio:.1f}\% relative to two levels on the continuous source "
    rf"(Table~\ref{{tab:main}}). The paired difference was \({delta['aba']['mean']:+.5f}\) "
    rf"(95\% CI {bounds(delta['aba'],5)}). Even its upper endpoint was below \(-0.01\). "
    rf"The ABC difference was \({delta['abc']['mean']:+.5f}\) (95\% CI {bounds(delta['abc'],5)}). "
    rf"Its 90\% interval {bounds(tost['interval90'],5)} fit within the margin "
    rf"(TOST \(p={tost['p_tost']*1e34:.2f}\times10^{{-34}}\)). "
    r"The upper endpoints for both harms were below 0.05. All four conditions held.",
    "",
    r"The ranking reversed on the two-point source. Clipping minus the fitted two-level rule was "
    rf"\({d['86']['clip_minus']['two']['aba']['mean']:+.5f}\) on ABA "
    rf"(95\% CI {bounds(d['86']['clip_minus']['two']['aba'],5)}). "
    r"Even the fixed bit produced a similar reduction relative to sign. These comparisons describe "
    r"this two-point source. They do not test equality between the magnitude rules."])
write("resolution-reference.tex",reference)
rows = []
for cell in ("85","86"):
    for key in ("below","at"):
        g=d[cell]["groups"][key]
        rows.append(row([labels[int(cell)-85],key.capitalize(),f"{g['members']:,}",
                    *[f"{g['harm'][k]:.5f}" for k in methods if k!="fixed"],
                    f"{g['aba']['clip']-g['aba']['two']:+.5f}"]))
write("resolution-groups.tex",table("llrrrrr",
    ["Source","Cap","Members","Sign","Two levels","Clipping",r"\(\Delta\)ABA"],
    rows,r"ABC harm by observed clipping status for each rule. The last column gives ABA MAE of clipping "
    r"minus two levels. Counts refer to members. These descriptive strata are defined by the same prefix for all rules.","groups"))
rows=[]
for cell in ("87","88","89","90","91"):
    by=d[cell]["methods"]
    rows.append(row([labels[int(cell)-85],*[f"{by[k]['harm']['mean']:.4f}" for k in ("sign","two","clip")],
                     bounds(by["clip"]["harm"]),f"{d[cell]['clip_minus']['two']['aba']['mean']:+.4f}"]))
write("resolution-shift.tex",table("lrrrrr",["Change","Sign","Two levels","Clipping","Clipping 95\\% CI",r"\(\Delta\)ABA"],
    rows,r"ABC harm under transfer, \(32\,768\) pairs per row. The final column gives clipping minus two-level "
    r"ABA MAE. Width denotes the half-width of the uniform novel amplitude. No parameter was refitted.","shift"))
rows=[]
for cell,stats in d.items():
    for k,v in stats["methods"].items():
        if k=="anchor":continue
        rows.append(row([labels[int(cell)-85] if k=="sign" else "",methods[k],f"{v['aba']:.5f}",
                         f"{v['abc']:.5f}",bounds(v["harm"],5)]))
    if cell!="91":rows.append(r"\midrule")
write("resolution-extra.tex",table("llrrr",["Evaluation","Rule","ABA MAE","ABC MAE","95\\% CI for ABC harm"],
                                  rows,r"Pointwise results including the fixed two-point rule. Within a row group, "
                                  r"all strategies see the same prefixes and outcomes.","extra"))
fig,axes=plt.subplots(1,2,figsize=(7.15,2.85),layout="constrained")
colors=["#59606d","#be511e","#006a77"]
x=np.linspace(0,1.5,601)
p=q["continuous"]
for color, key, y, style, mark in zip(colors,("sign","two","clip"),
    (np.full_like(x,p["sign"]),np.where(x<p["threshold"],p["low"],p["high"]),np.minimum(x,p["cap"])),
    ("--",":","-"),("s","^","o")):
    axes[0].plot(x,y,style,color=color,lw=2,label=methods[key])
    values=[d[k]["methods"][key]["harm"] for k in ("87","86","88","89")]
    axes[1].errorbar(np.array([.25,.50,.60,.75])+dict(sign=-.012,two=0.,clip=.012)[key],[a["mean"] for a in values],
        yerr=[a["upper"]-a["mean"] for a in values],fmt=mark+style,color=color,ms=4,capsize=3,lw=1.4)
axes[0].set(xlabel="Estimated magnitude",ylabel="Step size",xlim=(0,1.5),ylim=(0,1.15))
axes[0].legend(loc="upper left",fontsize=8,frameon=False,ncol=2,columnspacing=.8)
axes[1].axhline(.05,color="black",lw=.8,ls="--")
axes[1].text(.26,.0513,"Harm cap",fontsize=8)
axes[1].set(xlabel="Probability of a large return",ylabel="Mean ABC harm",xticks=[.25,.50,.60,.75],ylim=(.012,.059))
for ax,title in zip(axes,["A   Continuous calibration","B   Two-point transfer"]):
    ax.set_title(title,loc="left",fontsize=10,fontweight="bold")
    ax.spines[["right","top"]].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.grid(axis="y",color=".9",lw=.5)
fig.savefig(paper/"resolution.pdf",metadata={"CreationDate":None,"Creator":"Matplotlib"})
