"""Reproduce the statistical analysis from public aggregate pair counts only."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from statistics import NormalDist

BASE = Path(__file__).resolve().parents[1]
NAMES = {
    "zhanglab": "ZhangLab",
    "chexpert": "CheXpert",
    "sarscov2": "SARS-CoV-2 CT",
    "isic": "ISIC 2018",
    "br35h": "Br35H",
    "aptos": "APTOS 2019",
    "oct": "OCT2017",
}
SCORES = ["raw", "global", "near32", "random32", "scalar32", "near16", "near64"]


def run(base=BASE):
    inp = base / "data"
    out = base / "results"
    out.mkdir(exist_ok=True)
    audit = pd.read_csv(inp / "image_audit.csv").set_index("dataset").loc[list(NAMES)]
    cnt = pd.read_csv(inp / "concordance.csv")
    mom = pd.read_csv(inp / "paired_moments.csv").set_index(["dataset", "side"])
    checks = pd.read_csv(inp / "crosscheck.csv")
    assert len(cnt) == len(checks) == 49 and len(audit) == 7 and len(mom) == 14
    assert not cnt.isna().any().any() and not audit.isna().any().any()
    assert not cnt.duplicated(["dataset", "seed"]).any() and set(cnt.dataset) == set(NAMES)
    assert checks[["raw_vs_run_meta", "G_vs_archive", "R_vs_archive"]].abs().to_numpy().max() < 1e-8
    rows = []
    runs = []
    for ds, info in audit.iterrows():
        x = cnt[cnt.dataset == ds].sort_values("seed").reset_index(drop=True)
        assert list(x.seed) == list(range(7))
        n0, n1 = int(info.clean_n0), int(info.clean_n1)
        k = len(x)
        assert n0 <= info.n0 and n1 <= info.n1 and min(n0, n1) > 1
        diff = x.clean_near32_wins2 - x.clean_global_wins2
        assert (diff == x.changed_up2 - x.changed_down2).all()
        a = pd.DataFrame({"dataset": ds, "seed": x.seed})
        for pref, den in [("", 2 * info.n0 * info.n1), ("clean_", 2 * n0 * n1)]:
            for method in SCORES:
                count = x[pref + method + "_wins2"]
                assert count.between(0, den).all()
                a[("full_" if not pref else "") + method] = 100 * count / den
        a["delta"] = a.near32 - a["global"]
        a["vs_raw"] = a.near32 - a.raw
        a["vs_random"] = a.near32 - a.random32
        a["vs_scalar"] = a.near32 - a.scalar32
        a["up"] = 100 * x.changed_up2 / (2 * n0 * n1)
        a["down"] = 100 * x.changed_down2 / (2 * n0 * n1)
        a["full_delta"] = a.full_near32 - a.full_global
        assert np.allclose(a.delta, a.up - a.down, atol=1e-10)
        # Paired DeLong projection: averaged influence per image over seven fits,
        # not 7 independent observations of the same image. Stored sums are doubled.
        var = 0
        for side, n, other in [("pos", n1, n0), ("neg", n0, n1)]:
            h = mom.loc[(ds, side)]
            assert int(h.n) == n and int(h.sum2) == diff.sum()
            sample_var = (int(h.sum_sq) - int(h.sum2) ** 2 / n) / (n - 1) / (2 * k * other) ** 2
            assert sample_var >= 0
            var += sample_var / n
        est = float(a.delta.mean())
        se = 100 * var**0.5
        margin = NormalDist().inv_cdf(0.975) * se
        rec = {
            "dataset": ds,
            **a.drop(columns=["dataset", "seed"]).mean().to_dict(),
            "se": se,
            "lo": est - margin,
            "hi": est + margin,
            "positive_seeds": int((a.delta > 0).sum()),
            "seed_low": a.delta.min(),
            "seed_high": a.delta.max(),
            "clean_pairs": n0 * n1,
            "clean_n": n0 + n1,
            "drop": int(info.n0 + info.n1 - n0 - n1),
        }
        rows.append(rec)
        runs.append(a)
    d = pd.DataFrame(rows).set_index("dataset")
    r = pd.concat(runs, ignore_index=True)
    d["loo"] = (d.delta.sum() - d.delta) / (len(d) - 1)
    d.to_csv(out / "dataset_summary.csv", float_format="%.10f", lineterminator="\n")
    r.to_csv(out / "by_seed.csv", index=False, float_format="%.10f", lineterminator="\n")
    totals = {k: int(v) for k, v in audit.sum().items()}
    m = {
        k: float(v)
        for k, v in d[
            SCORES + ["delta", "vs_raw", "vs_random", "vs_scalar", "full_delta", "up", "down"]
        ]
        .mean()
        .items()
    }
    result = {
        "units": "AUROC multiplied by 100; changes in points",
        "audit": totals,
        "macro": m,
        "d16": m["near16"] - m["global"],
        "d64": m["near64"] - m["global"],
        "seed_wins": int((r.delta > 0).sum()),
        "n_positive_tasks": int((d.delta > 0).sum()),
        "n_lower_gt_zero": int((d.lo > 0).sum()),
        "raw_wins": int((d.vs_raw > 0).sum()),
        "median": float(d.delta.median()),
        "loo": [float(d.loo.min()), float(d.loo.max())],
        "excluding_overlapping_tasks": float(d.loc[audit.overlap == 0, "delta"].mean()),
        "weighted_by_image_count": float(np.average(d.delta, weights=d.clean_n)),
        "archive_max_abs_diff": float(
            checks[["raw_vs_run_meta", "G_vs_archive", "R_vs_archive"]].abs().to_numpy().max()
        ),
        "old_reference_unmatched": int((checks.raw_vs_historical_reference.abs() > 1e-8).sum()),
        "old_reference_max_abs_diff": float(checks.raw_vs_historical_reference.abs().max()),
    }
    # Additional OCT check. Recompute points and percentiles from group-level replicates.
    aux = json.loads((inp / "oct_bootstrap.json").read_text(encoding="utf-8"))
    reps = pd.read_csv(inp / "oct_replicates.csv")
    octcnt = pd.read_csv(inp / "oct_groups.csv")
    assert len(reps) == aux["bootstrap_reps"] == 2000 and len(octcnt) == 7
    assert (
        list(octcnt.seed) == list(range(7))
        and (octcnt.n0 == aux["n0"]).all()
        and (octcnt.n1 == aux["n1"]).all()
    )
    assert aux["n0"] + aux["n1"] + aux["n_overlap_clean"] == d.loc["oct", "clean_n"]
    for field, col in [("vs_global", "global2"), ("vs_raw", "raw2")]:
        est = float((100 * (octcnt.near2 - octcnt[col]) / (2 * octcnt.n0 * octcnt.n1)).mean())
        ci = np.quantile(reps[field], [0.025, 0.975]).tolist()
        assert abs(aux[field]["estimate"] - est) < 1e-9 and np.allclose(ci, aux[field]["interval"])
        aux[field] = dict(estimate=est, interval=ci)
    result["oct_group_check"] = aux
    result["macro_substituting_oct"] = (
        float(d.delta.sum() - d.loc["oct", "delta"]) + aux["vs_global"]["estimate"]
    ) / 7
    (out / "summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        d[
            [
                "raw",
                "global",
                "near32",
                "delta",
                "lo",
                "hi",
                "positive_seeds",
                "vs_raw",
                "vs_random",
                "vs_scalar",
                "up",
                "down",
                "loo",
                "drop",
            ]
        ]
        .round(4)
        .to_string()
    )
    print(json.dumps(result, indent=2))
    return d, r, result


if __name__ == "__main__":
    run()
