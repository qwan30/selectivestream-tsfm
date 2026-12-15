"""Run the author's selector on two constructed evaluation frames with identical features."""

from pathlib import Path
import subprocess
import sys

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

UPSTREAM = Path(__file__).resolve().parents[1] / "femux/upstream"
PIN = "5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6"


def main():
    source = "code/clustering/kmeans.py"
    original = subprocess.check_output(["git", "-C", UPSTREAM, "show", f"{PIN}:{source}"])
    if original.splitlines() != (UPSTREAM / source).read_bytes().splitlines():
        raise ValueError("selector source changed")
    sys.path.insert(0, str(UPSTREAM / "code"))
    from clustering.kmeans import test_kmeans

    cols = ["Density"]
    names = {0: "A_Metrics", 1: "B_Metrics"}
    features = pd.DataFrame({"Density": [0.0, 1.0, 2.0]})
    scale = StandardScaler().fit(features)
    clusters = KMeans(n_clusters=1, random_state=101, n_init=1).fit(
        pd.DataFrame(scale.transform(features), columns=cols)
    )
    selected = []
    for costs in ((1, 10), (10, 1)):
        rows = features.iloc[:2].copy()
        rows["A_Metrics"] = [1, costs[0]]
        rows["B_Metrics"] = [1, costs[1]]
        selected.append(test_kmeans(clusters, scale, rows, names, cols).iloc[0]["Cluster_Forecaster"])
    if selected != ["A_Metrics", "B_Metrics"]:
        raise RuntimeError(f"unexpected selected arms {selected}")
    print(f"First-row costs [1,1] and both feature rows fixed. Last-row cost [1,10] -> {selected[0]}. "
          f"Last-row cost [10,1] -> {selected[1]}.")


if __name__ == "__main__":
    main()
