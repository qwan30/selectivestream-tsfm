"""Reconstruct observed development input coverage using only ID columns."""
import csv
import json
from collections import defaultdict

from prepare import AZURE, PINS, STUDY, digest, members, role, tsv


def main():
    if digest(AZURE) != PINS[AZURE]:
        raise ValueError("Unexpected D01 archive")
    accesses = defaultdict(set)
    for kind, day, header, rows in members():
        if day != 1:
            continue
        for row in rows:
            owner, app, _ = row.split(b",", 2)
            owner, app = owner.decode(), app.decode()
            if role(owner) != "test":
                accesses[(owner,app)].add(kind)
    entries = [(owner,app,"B0",1,1,"day-1 selection input: " + ",".join(sorted(kinds)))
               for (owner,app),kinds in sorted(accesses.items())]
    with (STUDY / "b0/pilot/metadata.tsv").open() as f:
        for row in csv.DictReader(f,delimiter="\t"):
            hi = {"train":8, "calibration":10, "dev":12}[row["split"]]
            entries.append((row["owner_id"],row["app_id"],"B2",1,hi,"projected development trace"))
    for item in json.loads((STUDY / "femux/partition-v1/selection.json").read_text()):
        entries.append((item["owner"],item["app"],"B1",1,12,"raw partition rows copied"))
    tsv(STUDY / "b0/current-exposure.tsv","owner app stage first_day last_day access", entries)
    with (STUDY / "splits.tsv").open() as f:
        groups = {}
        blocks = set()
        for row in csv.DictReader(f,delimiter="\t"):
            group = row["source_id"] + "/" + row["source_group_id"]
            split = row["split"]
            if groups.setdefault(group,split) != split:
                raise ValueError("Cross-role group")
            if split != "excluded":
                normalized = {"test":"sealed_heldout","train":"train_dev","dev":"train_dev","calibration":"calibration_val"}[split]
                blocks.add((normalized,group,group,"unit"))
    if any(role(e[0]) == "test" or groups.get("D01/"+e[0]) in {"test","excluded"} for e in entries):
        raise ValueError("Held-out group in development ledger")
    tsv(STUDY / "b0/lineage.tsv","split block_id source_group_id usage_role", sorted(blocks))
    print(len(entries),"development accesses;",len(groups),"disjoint source groups;",len(blocks),"eligible inference units")


if __name__ == "__main__":
    main()
