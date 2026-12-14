"""Pilot deney özeti (GD 13. hafta, K6): BIST 100, Lojistik Regresyon, doğru kurulum ve (b) hatası.

(b) hatası danışmanın isteği üzerine 5, 10 ve 20 günlük pencereler için ayrı ayrı gösterilir.
Dönem sonu raporundaki pilot tabloları ve şekilleri bu betikten gelir.

Kullanım:
  python src/deney.py --veri bist --model lr --kurulum dogru b5 b10 b20 --wf
  python src/ozet.py          (bütün koşullar varsa)
  python src/pilot.py
Girdi : results/ozet/*.csv (ozet.py çıktısı), data/raw/xu100.csv
Çıktı : results/pilot/PILOT.md, *.csv, *.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = ["Arial", "DejaVu Sans"]  # rapor metniyle aynı yazı tipi
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bolme  # noqa: E402
import kurulumlar  # noqa: E402
from veri import KOK  # noqa: E402

OZET = KOK / "results" / "ozet"
PILOT = KOK / "results" / "pilot"
KOSULLAR = ("dogru", "b5", "b10", "b20")
AD = {"dogru": "Doğru", "b5": "(b5)", "b10": "(b10)", "b20": "(b20)"}
RENK = {"ic": "#2a78d6", "E": "#eb6834"}
ETIKET = {"ic": "Raporlanan (iç test)", "E": "Gerçek (dış test E)"}


def oku(ad: str) -> pd.DataFrame:
    df = pd.read_csv(OZET / ad)
    if "veri" in df:
        df = df[df["veri"] == "bist"]
    return df[df["model"] == "lr"].drop(columns=["veri", "model"], errors="ignore")


def tr(x: float, hane: int = 1, isaret: bool = False) -> str:
    """Türkçe sayı biçimi: 1.092,4"""
    s = f"{x:+,.{hane}f}" if isaret else f"{x:,.{hane}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def basarim() -> pd.DataFrame:
    os_, ga, mc, so = (oku(f) for f in ("ortalama_std.csv", "bootstrap_ga.csv", "mcnemar.csv",
                                        "sizinti_olculeri.csv"))
    ga = ga[ga["metrik"] == "dogruluk"].set_index("kurulum")
    so = so[so["metrik"] == "dogruluk"].set_index("kurulum")
    o = os_.set_index(["kurulum", "degerlendirme"])
    m = mc.set_index(["kurulum", "kapsam"])["medyan_p"]
    satirlar = []
    for k in KOSULLAR:
        ic, E = o.loc[(k, "ic")], o.loc[(k, "E")]
        s = {"kurulum": k, "ic_gun": int(ic["n_test"]), "raporlanan": ic["dogruluk_mean"],
             "gercek": E["dogruluk_mean"], "gercek_alt": ga.loc[k, "M_E_alt"], "gercek_ust": ga.loc[k, "M_E_ust"],
             "std_ic": ic["dogruluk_std"], "std_E": E["dogruluk_std"],
             "cogunluk_ic": ic["cogunluk_referansi_mean"], "cogunluk_E": E["cogunluk_referansi_mean"],
             "yanilsama_payi": ic["dogruluk_mean"] - E["dogruluk_mean"]}
        for ad, x in (("ic", ic), ("E", E)):
            p = x["n_pozitif"] / x["n_test"]
            s |= {f"f1_{ad}": x["f1_mean"], f"hep_yukselis_f1_{ad}": 2 * p / (1 + p),
                  f"dengeli_dogruluk_{ad}": x["dengeli_dogruluk_mean"], f"mcc_{ad}": x["mcc_mean"]}
        if k != "dogru":
            s |= {"delta_R": so.loc[k, "delta_R_ort"], "delta_E": so.loc[k, "delta_E_ort"],
                  "mcnemar_p_ic": m[(k, "ic")], "mcnemar_p_E": m[(k, "E")]}
        satirlar.append(s)
    return pd.DataFrame(satirlar)


def walk_forward() -> pd.DataFrame:
    _, y, _, b = kurulumlar.bist_temel()
    w = oku("ortalama_std.csv")
    w = w[w["degerlendirme"].str.startswith("wf_")].set_index("degerlendirme")
    satirlar = []
    for k, egitim, test in bolme.walk_forward_bist(b.D):
        gunler = b.gecerli[test]
        p = float(y.loc[gunler].mean())
        satirlar.append({"blok": k, "egitim_gun": len(egitim), "test_bas": gunler[0].strftime("%d.%m.%Y"),
                         "test_son": gunler[-1].strftime("%d.%m.%Y"),
                         "dogruluk": w.loc[f"wf_{k}", "dogruluk_mean"], "cogunluk_referansi": max(p, 1 - p),
                         "dengeli_dogruluk": w.loc[f"wf_{k}", "dengeli_dogruluk_mean"],
                         "mcc": w.loc[f"wf_{k}", "mcc_mean"]})
    return pd.DataFrame(satirlar)


def maliyet() -> pd.DataFrame:
    s = oku("simulasyon.csv")
    s = s[s["kurulum"].isin(KOSULLAR)]
    return s[["kurulum", "degerlendirme", "maliyet", "yorum", "islem_sayisi", "toplam_getiri", "al_tut_getiri"]]


# ------------------------------------------------------------------ Şekiller

def _sade(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#e4e4e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=10)


def sekil_basarim(t: pd.DataFrame):
    referans = 100 * t["cogunluk_E"].iloc[0]
    fig, ax = plt.subplots(figsize=(8, 3.7))
    x, w = np.arange(len(t)), 0.34
    for j, (deg, sutun) in enumerate((("ic", "raporlanan"), ("E", "gercek"))):
        konum = x + (j - 0.5) * (w + 0.02)
        ax.bar(konum, 100 * t[sutun], w, color=RENK[deg], label=ETIKET[deg])
        for xi, v in zip(konum, 100 * t[sutun]):
            ax.text(xi, v - 2, f"%{tr(v)}", ha="center", va="top", fontsize=9.5, color="white", weight="bold")
    ax.axhline(referans, color="#555555", lw=1, ls="--", label=f"Çoğunluk sınıfı referansı (E, %{tr(referans)})")
    ax.set_xticks(x, [AD[k] for k in t["kurulum"]])
    ax.set_ylabel("Doğruluk (%)")
    ax.set_ylim(0, 100)
    _sade(ax)
    ax.legend(fontsize=9, frameon=False, loc="upper right", ncol=3, bbox_to_anchor=(1.0, 1.14))
    fig.tight_layout()
    fig.savefig(PILOT / "pilot_raporlanan_gercek.png", dpi=200)
    plt.close(fig)


def sekil_maliyet(m: pd.DataFrame):
    """Raporlanan ve gerçek getiriler farklı büyüklükte olduğu için ayrı panellerde verilir."""
    tonlar = ("#8db9ec", "#2a78d6", "#14427c")
    s = m[(m["yorum"] == "islem")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, deg in zip(axes, ("ic", "E")):
        for j, c in enumerate(sorted(s["maliyet"].unique())):
            g = s[(s["degerlendirme"] == deg) & (s["maliyet"] == c)].set_index("kurulum").loc[list(KOSULLAR)]
            konum = np.arange(len(KOSULLAR)) + (j - 1) * 0.27
            v = 100 * g["toplam_getiri"].to_numpy()
            ax.bar(konum, v, 0.25, color=tonlar[j], label=f"Maliyet %{tr(100 * c)}" if c else "Maliyetsiz")
            for xi, vi in zip(konum, v):
                ax.annotate(tr(vi, 0 if deg == "ic" else 1), (xi, vi), xytext=(0, 3 if vi >= 0 else -3), textcoords="offset points",
                            ha="center", va="bottom" if vi >= 0 else "top", fontsize=7.5, color="#333333",
                            bbox=dict(facecolor="white", edgecolor="none", pad=0.6), zorder=5)
        al_tut = 100 * s[(s["degerlendirme"] == deg) & (s["maliyet"] == 0) & (s["kurulum"] == "dogru")]["al_tut_getiri"].iloc[0]
        cizgi = ax.axhline(al_tut, color="#555555", lw=1, ls="--", label=f"Al-tut, maliyetsiz (%{tr(al_tut)})")
        if deg == "E":
            ax.set_ylim(-70, 25)
            ax.legend(handles=[cizgi], fontsize=8.5, frameon=False, loc="upper right")
        else:
            ax.set_ylim(-170, 1180)
        ax.axhline(0, color="#777777", lw=0.8)
        ax.set_xticks(range(len(KOSULLAR)), [AD[k] for k in KOSULLAR])
        ax.set_title(ETIKET[deg], fontsize=10, loc="left")
        ax.yaxis.set_major_formatter(lambda v, _: tr(v, 0))
        _sade(ax)
    axes[0].set_ylabel("Toplam getiri (%)")
    axes[0].legend(fontsize=8.5, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(PILOT / "pilot_maliyet.png", dpi=200)
    plt.close(fig)


def md(df: pd.DataFrame) -> str:
    bas = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    return bas + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False))


def main():
    PILOT.mkdir(parents=True, exist_ok=True)
    t, w, m = basarim(), walk_forward(), maliyet()
    t.to_csv(PILOT / "basarim.csv", index=False, float_format="%.6g")
    w.to_csv(PILOT / "walk_forward.csv", index=False, float_format="%.6g")
    m.to_csv(PILOT / "maliyet.csv", index=False, float_format="%.6g")
    sekil_basarim(t)
    sekil_maliyet(m)
    goster = t.round(4).assign(**{k: t[k].map(lambda p: f"{p:.3g}") for k in ("mcnemar_p_ic", "mcnemar_p_E")})
    metin = ["# Pilot deney: BIST 100, Lojistik Regresyon", "",
             "Doğru kurulum ve (b) hatası (5, 10 ve 20 günlük pencere). Raporlanan = kurulumun kendi iç testi; "
             "gerçek = aynı modelin dış test dönemi E'deki başarımı. LR deterministik olduğu için 5 tohumda "
             "std = 0'dır.", "", "## Başarım", "", md(goster), "", "## Walk-forward (doğru kurulum)", "",
             md(w.round(4)), "", f"Bloklar arası ortalama {w['dogruluk'].mean():.4f}, std {w['dogruluk'].std(ddof=1):.4f}.",
             "", "## Maliyet duyarlılığı", "", "`islem`: alım ve satımda ayrı ayrı c; `cift`: al-sat çifti başına c.",
             "", md(m.round(4)), ""]
    (PILOT / "PILOT.md").write_text("\n".join(metin), encoding="utf-8")
    print("\n".join(metin))


if __name__ == "__main__":
    main()
