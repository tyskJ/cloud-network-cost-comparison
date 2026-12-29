"""calc.py から呼ばれるグラフ出力"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter, MaxNLocator
import calc as K

COL = {"AWS": "#f47230", "Azure": "#257de0", "GCP": "#00b894", "OCI": "#333333"}
LS = {"AWS": "-", "Azure": (0, (7, 2)), "GCP": (0, (4, 1.5, 1, 1.5)), "OCI": (0, (1.5, 1.2))}
SEG = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"
fams = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = next(f for f in ("Hiragino Sans", "Hiragino Sans GB", "Noto Sans CJK JP", "Yu Gothic", "IPAexGothic") if f in fams)
plt.rcParams.update({"axes.unicode_minus": False, "text.color": INK, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "font.size": 11})
usd = FuncFormatter(lambda v, _: f"${v:,.0f}")

def frame(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#bbbbbb"); ax.tick_params(length=0); ax.set_axisbelow(True)

def lines(ax, f, mx, base, names=None, unit="TB", notes=()):
    names = names or {}
    div = 1 if unit == "GB" else 1024
    xs = [mx * i / 600 for i in range(601)]
    for c in K.CL:
        ax.plot([x / div for x in xs], [K.tot(f, c, x) for x in xs], color=COL[c], ls=LS[c], lw=2.2, label=names.get(c, c), solid_capstyle="round")
    top = max(K.tot(f, c, mx) for c in K.CL)
    ax.set_ylim(-top * .015, top * 1.08); ax.set_xlim(0, mx / div)
    ends = sorted((K.tot(f, c, mx), c) for c in K.CL); ys = [v for v, _ in ends]; gap = top * .062
    for _ in range(200):  # 近いラベルを上下に均等に離す
        for i in range(3):
            o = gap - (ys[i + 1] - ys[i])
            if o > 0: ys[i] -= o / 2; ys[i + 1] += o / 2
    for (v, c), y in zip(ends, ys):
        ax.annotate(f"{names.get(c, c)}  ${v:,.0f}", (mx / div, v), (mx / div * 1.03, y), va="center", fontsize=10.5, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=COL[c], lw=1, shrinkA=0, shrinkB=0))
    if base and base < mx:
        ax.axvline(base / div, color="#999999", lw=1, ls=":")
        ax.text(base / div, top * 1.085, f"基準値 {base/div:g}{unit}", ha="center", va="bottom", fontsize=9.5, color=SUB)
    for x, yy, t, dx, dy in notes:
        ax.annotate(t, (x / div, yy), (dx / div, dy), fontsize=9.5, color=SUB, ha="left", va="center", arrowprops=dict(arrowstyle="-", color="#999999", lw=.8))
        ax.plot([x / div], [yy], "o", ms=6, mfc="white", mec=INK, mew=1.2, zorder=5)
    ax.yaxis.set_major_formatter(usd); ax.yaxis.set_major_locator(MaxNLocator(6)); ax.grid(axis="y", color=GRID, lw=.8); frame(ax)

def fig(name, title, sub, f, mx, base, xlabel, **kw):
    fg, ax = plt.subplots(figsize=(9.6, 5.4)); fg.subplots_adjust(left=.09, right=.78, top=.80, bottom=.12)
    lines(ax, f, mx, base, **kw); ax.set_xlabel(xlabel); done(fg, ax, name, title, sub)

def done(fg, ax, name, title, sub):
    fg.text(.03, .955, title, fontsize=15, fontweight="bold", va="center"); fg.text(.03, .905, sub, fontsize=10.5, color=SUB, va="center")
    fg.savefig(K.DOCS / "images" / f"{name}.png", dpi=170, facecolor="white"); plt.close(fg)

def stack(name, title, f, base):
    fg, ax = plt.subplots(figsize=(9.6, 3.9)); fg.subplots_adjust(left=.09, right=.93, top=.70, bottom=.12)
    d = {c: f(c, base) for c in K.CL}; keys = [k for k in d["AWS"] if any(d[c][k] > 0 for c in K.CL)]
    mx = max(sum(v.values()) for v in d.values())
    left = dict.fromkeys(K.CL, 0)
    for k, col in zip(keys, SEG):
        for i, c in enumerate(K.CL):
            v = d[c][k]; ax.barh(i, v, left=left[c], height=.56, color=col, edgecolor="white", lw=2, label=k if i == 0 else None)
            if v > mx * .06: ax.text(left[c] + v / 2, i, f"{v:,.0f}", ha="center", va="center", fontsize=10, color=INK, bbox=dict(boxstyle="round,pad=.2", fc="white", ec="none", alpha=.85))
            left[c] += v
    for i, c in enumerate(K.CL): ax.text(left[c] + mx * .012, i, f"${left[c]:,.0f}", va="center", fontweight="bold")
    ax.set_yticks(range(4), K.CL, fontsize=12, color=INK); ax.invert_yaxis(); ax.set_xlim(0, mx * 1.1); ax.xaxis.set_major_formatter(usd); ax.grid(axis="x", color=GRID, lw=.8); frame(ax)
    fg.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.02, .86), ncol=5, frameon=False, fontsize=10.5, handlelength=1, columnspacing=1.4)
    fg.text(.03, .93, title, fontsize=15, fontweight="bold", va="center"); fg.savefig(K.DOCS / "images" / f"{name}.png", dpi=170, facecolor="white"); plt.close(fg)

def main():
    T = K.TB; t = K.tot
    fg, (a, b) = plt.subplots(1, 2, figsize=(12.4, 5.2)); fg.subplots_adjust(left=.06, right=.89, top=.78, bottom=.12, wspace=.62)
    lines(a, K.small, 200, 100, unit="GB"); lines(b, K.small, 1024, 100, unit="GB")
    a.set_xlabel("インターネット向け送信（GB／月）0〜200GBの拡大"); b.set_xlabel("インターネット向け送信（GB／月）0〜1TB")
    done(fg, a, "small", "小規模Web：月100GBなら、どこを選んでも16ドル以内", "VM 1台＋パブリックIPv4 1個。AWSとAzureは100GB、GCPは1GiBで無料枠が終わる")
    fig("business", "マルチAZの業務システム：送信以外の料金が効く", "送信：AZ間：NAT＝1：5：1で増やした場合の月額（LB、IPv4を含む）", K.business, 10 * T, T, "インターネット向け送信（TB／月）",
        notes=[(4628, t(K.business, "GCP", 4628), "約4.5TBで\nAzureとGCPが逆転", 5700, 620)])
    stack("business_breakdown", "業務システムの内訳（送信1TB／月）", K.business, T)
    fg, (a, b) = plt.subplots(1, 2, figsize=(12.4, 5.2), sharey=True); fg.subplots_adjust(left=.06, right=.89, top=.76, bottom=.12, wspace=.55)
    for ax, f, n in ((a, K.peering, "ピアリング"), (b, K.hub, "ハブ経由")):
        lines(ax, f, 50 * T, 10 * T); ax.set_xlabel(f"{n}：VPC間の通信（TB／月）")
    m = t(K.hub, "Azure", 50 * T); a.set_ylim(-m * .015, m * 1.08)
    for ax in (a, b): ax.texts[-1].set_y(m * 1.085)
    b.tick_params(labelleft=True)
    done(fg, a, "vpc", "VPC間接続：つなぎ方で料金が変わる", "同一リージョンの3つのVPC、通信の半分がAZをまたぐ場合。左右の縦軸は同じ目盛り")
    fig("direct", "大容量の直接配信：3社はほぼ横並び", "インターネット向け送信料金のみ（GCPはPremium Tier）", K.direct, 100 * T, 50 * T, "インターネット向け送信（TB／月）",
        notes=[(10 * T, 0, "OCIは10TBまで無料", 14 * T, 900)])
    fig("cdn", "CDN経由の配信：従量課金だとGCPが下がる", "平均1MB／件、キャッシュミス5%と仮定。OCIはCDNを使わない直接配信", K.cdn, 100 * T, 50 * T, "CDNからの配信（TB／月）", names={"OCI": "OCI（直接）"})
    fig("hybrid", "オンプレ接続＋DR：固定費より従量課金が効く", "専用線1Gbps×1本、リージョン間は専用線の送信量の半分（回線事業者の費用は含まない）", K.hybrid, 50 * T, 10 * T, "専用線経由の送信（TB／月）",
        notes=[(20 * T, t(K.hybrid, "OCI", 20 * T), "OCIはリージョン間が\n10TBを超えると課金", 24 * T, 1150)])
    stack("hybrid_breakdown", "オンプレ接続＋DRの内訳（専用線10TB、リージョン間5TB／月）", K.hybrid, 10 * T)
