"""Count requests in the predeclared dev frame and report the pilot's share."""
import csv
import json
from collections import Counter, defaultdict

from prepare import STUDY, members, minutes, role, tsv


def main():
    with (STUDY / "b0/pilot/metadata.tsv").open() as f:
        pilot = {r["app_id"] for r in csv.DictReader(f,delimiter="\t") if r["split"]=="dev"}
    volume = Counter()
    present = defaultdict(set)
    for kind, day, _, rows in members():
        if not kind.startswith("invocations") or day not in (11,12):
            continue
        for row in rows:
            owner_b, app_b, _, _, payload = row.split(b",",4)
            if role(owner_b.decode())!="dev":
                continue
            app = app_b.decode()
            count = int(minutes(payload).sum())
            present[day].add(app)
            for key in ("all", "pilot" if app in pilot else "other"):
                volume[day,key] += count
    out=STUDY/"b0"
    tsv(out/"dev-denominators.tsv","day present_dev_apps sample_apps observed_dev_requests sample_requests request_percent",
        [(d,len(present[d]),len(pilot),volume[d,"all"],volume[d,"pilot"],100*volume[d,"pilot"]/volume[d,"all"]) for d in (11,12)])
    tsv(out/"dev-denominator-exposure.tsv","source stage day app access",
        [("D01","B2-coverage",d,a,"invocation counts pooled for dev denominator") for d in (11,12) for a in sorted(present[d])])
    print(json.dumps({d:volume[d,"all"] for d in (11,12)}))


if __name__ == "__main__":
    main()
