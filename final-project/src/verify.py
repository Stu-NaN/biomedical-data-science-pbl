"""Standard-library cross-check of archived numbers, Word tables and timed slide notes."""
import csv, json, re, zipfile
from pathlib import Path
from statistics import mean
from math import isclose
from xml.etree import ElementTree as ET
from fractions import Fraction

base = Path(__file__).resolve().parents[1]


def csvdata(p):
    with (base / p).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify():
    if not __debug__:
        raise RuntimeError("Assertions required; do not run with -O")
    audit = {r["dataset"]: r for r in csvdata("data/image_audit.csv")}
    counts = csvdata("data/concordance.csv")
    ds = csvdata("results/dataset_summary.csv")
    res = json.loads((base / "results/summary.json").read_text())
    assert len(counts) == 49 and len(ds) == len(audit) == 7
    assert sum(int(a["clean_n0"]) + int(a["clean_n1"]) for a in audit.values()) == 7261
    estimates = []
    for r in ds:
        task = r["dataset"]
        a = audit[task]
        den = 2 * int(a["clean_n1"]) * int(a["clean_n0"])
        vals = []
        for row in (j for j in counts if j["dataset"] == task):
            diff = int(row["clean_near32_wins2"]) - int(row["clean_global_wins2"])
            assert diff == int(row["changed_up2"]) - int(row["changed_down2"])
            vals.append(Fraction(diff * 100, den))
            if task == "chexpert" and row["seed"] == "0":
                assert vals[-1] == Fraction("0.5888")
        assert len(vals) == 7 and isclose(mean(vals), float(r["delta"]), abs_tol=1e-9)
        estimates.append(mean(vals))
    assert isclose(mean(estimates), res["macro"]["delta"], abs_tol=1e-12)
    assert res["seed_wins"] == 47 and res["raw_wins"] == 6 and res["old_reference_unmatched"] == 12
    assert (
        len(csvdata("data/oct_replicates.csv")) == 2000
        and res["oct_group_check"]["kept_groups"] == 408
    )
    assert len(list((base / "figures").glob("*.png"))) == 5
    doc = next((base / "paper").glob("*.docx"))
    deck = next((base / "talk").glob("*.pptx"))
    with zipfile.ZipFile(doc) as z:
        assert z.testzip() is None
        root = ET.fromstring(z.read("word/document.xml"))
        tables = root.findall(".//{*}tbl")
        assert len(tables) == 4
        rows = tables[2].findall("{*}tr")
        assert len(rows) == 9
        for r, row in zip(ds + [res["macro"]], rows[1:]):
            cells = ["".join(c.itertext()) for c in row.findall("{*}tc")]
            for k, v in zip(["raw", "global", "near32", "delta", "vs_raw"], cells[1:6]):
                assert float(v.replace("−", "-")) == round(float(r[k]), 2)
        text = "".join(root.itertext())
        assert all(
            v in text
            for v in (
                "0.5888",
                "7,261",
                "0.517",
                "2,000",
                "−0.47",
                "408",
                "91.87",
                "84.79",
                "85.91",
            )
        )
    notes = (
        (base / "talk/逐页讲稿与答辩.md")
        .read_text(encoding="utf-8-sig")
        .split("\n---")[0]
        .split("\n## ")[1:]
    )
    with zipfile.ZipFile(deck) as z:
        assert z.testzip() is None and len(notes) == 12
        assert len([f for f in z.namelist() if re.fullmatch("ppt/slides/slide[0-9]+.xml", f)]) == 12
        for i, n in enumerate(notes, 1):
            tree = ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml"))
            script = "".join(e.text or "" for e in tree.findall(".//{*}t"))
            assert "".join(n.split()) in "".join(script.split()), i
    assert doc.with_suffix(".pdf").read_bytes()[:4] == b"%PDF"
    print(
        "OK: 49 runs, 7 task means, 2,000 grouped replicates, 4 Word tables, 5 plots, 12 timed notes. Macro change:",
        float(mean(estimates)),
    )


if __name__ == "__main__":
    verify()
