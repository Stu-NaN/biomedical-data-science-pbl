"""Draw the paper and talk figures using only published aggregate results."""
import json
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from analyze import BASE, NAMES, np, pd

font = next(
    (
        f
        for f in (
            "Microsoft YaHei",
            "Noto Sans CJK SC",
            "Source Han Sans SC",
            "PingFang SC",
            "SimHei",
            "WenQuanYi Zen Hei",
        )
        if f in fm.get_font_names()
    ),
    None,
)
if not font:
    raise RuntimeError("Please install Noto Sans CJK SC or specify a Chinese font in figures.py")
mpl.rcParams.update(
    {
        "font.family": font,
        "font.size": 12,
        "axes.unicode_minus": False,
        "savefig.dpi": 320,
        "figure.facecolor": "white",
    }
)
ink = "#152D42"
sea = "#006F70"
dim = "#506579"
rust = "#AF492F"
light = "#D7E2E7"
pale = "#EDF6F5"
out = BASE / "figures"
out.mkdir(exist_ok=True)
d = pd.read_csv(BASE / "results/dataset_summary.csv").set_index("dataset").loc[list(NAMES)]
r = pd.read_csv(BASE / "results/by_seed.csv")
s = json.loads((BASE / "results/summary.json").read_text())
m = s["macro"]


def canvas(w, h, x1, x2, y1, y2):
    fig = plt.figure(figsize=(w, h))
    a = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    a.set(xlim=(x1, x2), ylim=(y1, y2))
    a.axis("off")
    return a


def txt(x, y, text, col=ink, size=12, align="left", bold=False):
    plt.text(
        x,
        y,
        text,
        va="center",
        ha=align,
        color=col,
        fontsize=size,
        weight="bold" if bold else "normal",
    )


def save(k):
    plt.savefig(out / (k + ".png"), metadata={"Software": "PBL / aggregate plots"})
    plt.close()


def forest():
    a = canvas(10.4, 4.55, -1.46, 6.08, -1.54, 7.5)
    a.axhspan(0.54, 1.46, color=pale, lw=0)
    for j in range(5):
        a.plot([j, j], [-0.49, 6.49], color=dim if j == 0 else light, lw=1.2 if not j else 0.8)
        txt(j, -0.78, str(j), dim, 11, "center")
    txt(-1.43, 7.01, "影像任务", dim, 12, bold=True)
    txt(2, 7.01, "近邻与全库的差值（百分点）", dim, 12, "center", True)
    txt(5.05, 7.01, "均值  [95% 区间]", dim, 12, "center", True)
    for i, (k, row) in enumerate(d.iterrows()):
        y = 6 - i
        txt(-1.43, y, NAMES[k], ink, 11.9, bold=k == "aptos")
        a.plot(
            [row.lo, row.hi], [y, y], lw=2, color=sea, marker="|", markersize=8, markeredgewidth=1.5
        )
        a.scatter(row.delta, y, s=70, color=sea, zorder=5, ec="white", lw=1)
        txt(
            5.06,
            y,
            f"{row.delta:+.2f}  [{row.lo:.2f}, {row.hi:.2f}]",
            ink,
            11.7,
            "center",
            k == "aptos",
        )
    txt(2, -1.25, "0 表示两种评分的 AUROC 相同", dim, 10.6, "center")
    save("forest")


def grid(by_seed=False):
    data = (
        r.pivot(index="dataset", columns="seed", values="delta").loc[list(NAMES)]
        if by_seed
        else d[["delta", "vs_random", "vs_scalar", "vs_raw"]]
    )
    cols = [f"种子 {i}" for i in range(7)] if by_seed else ["对全库", "对随机 32", "对单尺度", "对原始分数"]
    n = len(cols)
    a = canvas(10.2, 4.24, -0.215 * n, n, -1.50, 7.55)
    for i, c in enumerate(cols):
        txt(i + 0.5, 7.06, c, dim, 11.7, "center", True)
    for yi, (k, row) in enumerate(data.iterrows()):
        y = 6 - yi
        txt(-0.211 * n, y, NAMES[k], ink, 11.7, bold=k == "oct")
        for x, v in enumerate(row):
            u = min(0.98, 0.065 + abs(v) / 5.45) if v > 0 else 0.85
            color = 1 - (1 - np.array(to_rgb(sea if v > 0 else rust))) * u
            a.add_patch(plt.Rectangle((x + 0.01, y - 0.47), 0.98, 0.94, facecolor=color, lw=0))
            txt(x + 0.5, y, f"{v:+.2f}", "white" if u > 0.62 else ink, 12.2, "center", u > 0.62)
    txt(-0.211 * n, -1, "均值", ink, 11.6, bold=True)
    for x, v in enumerate(data.mean()):
        txt(x + 0.5, -1, f"{v:+.2f}", sea, 12.2, "center", True)
    save("seeds" if by_seed else "controls")


def movement():
    a = canvas(10.2, 4.33, -3.35, 5.8, -1.58, 7.45)
    txt(-3.31, 7, "影像任务", dim, 12, bold=True)
    txt(-0.93, 7, "排序变差", rust, 12, "center", True)
    txt(2.15, 7, "排序改善", sea, 12, "center", True)
    txt(5.25, 7, "净变化", ink, 12, "center", True)
    for y, (k, row) in enumerate(d.iloc[::-1].iterrows()):
        txt(-3.31, y, NAMES[k], ink, 11.8)
        a.barh(y, -row.down, 0.46, color=rust)
        a.barh(y, row.up, 0.46, color=sea)
        txt(-row.down - 0.08, y, f"{row.down:.2f}", rust, 11.2, "right")
        txt(row.up + 0.08, y, f"{row.up:.2f}", sea, 11.2)
        txt(5.25, y, f"{row.delta:+.2f}", ink, 12, "center", True)
    a.plot([0, 0], [-0.5, 6.5], lw=0.9, color=ink)
    a.axhline(-0.55, color=light, lw=0.8)
    txt(-3.31, -1.03, "宏平均", ink, 11.8, bold=True)
    txt(-0.93, -1.03, f"{m['down']:.3f}", rust, 12, "center", True)
    txt(2.15, -1.03, f"{m['up']:.3f}", sea, 12, "center", True)
    txt(5.25, -1.03, f"{m['delta']:+.3f}", ink, 12, "center", True)
    save("movement")


def octplot():
    a = canvas(10.3, 3.05, -3.54, 4.67, -1.19, 3.95)
    for j in range(-1, 3):
        a.plot([j, j], [-0.36, 3.35], lw=1, color=dim if j == 0 else light)
        txt(j, -0.77, str(j), dim, 11, "center")
    for i, (side, label, col) in enumerate(
        [("vs_global", "近邻 − 全库", sea), ("vs_raw", "近邻 − 原始", rust)]
    ):
        q = s["oct_group_check"][side]
        x = q["estimate"]
        l, h = q["interval"]
        y = 2.58 - i * 1.75
        txt(-3.46, y, label, ink, 14, bold=True)
        a.plot([l, h], [y, y], lw=2.4, color=col, marker="|", markersize=11, markeredgewidth=1.5)
        a.scatter(x, y, color=col, s=110, zorder=5, ec="white", lw=1)
        txt(3.48, y, f"{x:+.2f}  [{l:.2f}, {h:.2f}]", col, 13, "center", True)
    txt(0.3, 3.58, "AUROC 差值（百分点）", dim, 11.4, "center")
    txt(3.48, 3.58, "均值  [95% 分组区间]", dim, 11.4, "center")
    save("oct")


if __name__ == "__main__":
    forest()
    grid()
    grid(True)
    movement()
    octplot()
