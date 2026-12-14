"""Sonuç özetleri, istatistikler, simülasyon ve şekiller (yol haritası 3.4–3.7, 8.3).

Kullanım: python src/ozet.py      (önce: python src/deney.py --hepsi)
Girdi : results/results.csv, results/tahminler/*.npz
Çıktı : results/ozet/*.csv, results/ozet/OZET.md, results/sekiller/*.png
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
import kurulumlar  # noqa: E402
import metrikler  # noqa: E402
import simulasyon  # noqa: E402
from deney import ESIK, SONUC, TAHMIN  # noqa: E402
from veri import KOK  # noqa: E402

OZET = KOK / "results" / "ozet"
SEKIL = KOK / "results" / "sekiller"
BIRINCIL = {"bist": ["dogruluk", "f1"], "fraud": ["kesinlik", "duyarlilik", "f1"]}
IKINCIL = ["dengeli_dogruluk", "roc_auc", "pr_auc", "mcc"]
B = 2000
AD = {"dogru": "Doğru", "a": "(a) rastgele bölme", "b5": "(b5)", "b10": "(b10)", "b20": "(b20)",
      "b_hepsi": "(b) hepsi", "c": "(c) SMOTE önce", "d": "(d) ölçekleme önce", "hepsi": "Hepsi"}
MODEL_AD = {"lr": "LR", "rf": "RF", "xgb": "XGBoost"}


def ort_std(s: pd.Series) -> str:
    return f"{s.mean():.4f} ± {s.std(ddof=1):.4f}"


def tahmin_oku(veri_adi, kurulum, model, tohum):
    return np.load(TAHMIN / f"{veri_adi}__{kurulum}__{model}__{tohum}.npz", allow_pickle=False)


# ------------------------------------------------------------------ Tablolar

def ortalama_std(df):
    metr = metrikler.METRIKLER
    g = df.groupby(["veri", "kurulum", "model", "degerlendirme"], sort=False)
    ozet = g[list(metr)].agg(["mean", "std"])
    ozet.columns = [f"{m}_{a}" for m, a in ozet.columns]
    ozet["n_tohum"] = g.size()
    ozet["n_test"] = g["n_test"].mean()
    ozet["n_pozitif"] = g["n_pozitif"].mean()
    ozet["n_sentetik_test"] = g["n_sentetik_test"].mean()
    ozet["rastgelelik_kaynagi"] = g["rastgelelik_kaynagi"].first()
    return ozet.reset_index()


def sizinti_olculeri(df):
    """Δ_R, Δ_E, yanılsama payı ve net yanılsama payı; tohumlar eşlenir (hatalı i – doğru i)."""
    satirlar = []
    ana = df[df["degerlendirme"].isin(["ic", "E"])]
    for (veri_adi, model), g in ana.groupby(["veri", "model"]):
        p = g.pivot_table(index=["kurulum", "tohum"], columns="degerlendirme",
                          values=BIRINCIL[veri_adi] + IKINCIL)
        for kurulum in kurulumlar.KURULUMLAR[veri_adi][1:]:
            if kurulum not in p.index.get_level_values(0):
                continue
            for m in BIRINCIL[veri_adi] + IKINCIL:
                h_ic, h_E = p.loc[kurulum][(m, "ic")], p.loc[kurulum][(m, "E")]
                d_ic, d_E = p.loc["dogru"][(m, "ic")], p.loc["dogru"][(m, "E")]
                olcu = {"delta_R": h_ic - d_ic, "delta_E": h_E - d_E,
                        "yanilsama_payi": h_ic - h_E, "net_yanilsama_payi": (h_ic - h_E) - (d_ic - d_E)}
                s = {"veri": veri_adi, "model": model, "kurulum": kurulum, "metrik": m,
                     "raporlanan": h_ic.mean(), "gercek": h_E.mean(),
                     "dogru_raporlanan": d_ic.mean(), "dogru_gercek": d_E.mean()}
                for ad, v in olcu.items():
                    s[f"{ad}_ort"], s[f"{ad}_std"] = v.mean(), v.std(ddof=1)
                satirlar.append(s)
    return pd.DataFrame(satirlar)


def mcnemar_tablosu(df):
    satirlar = []
    for veri_adi in df["veri"].unique():
        for model in df.loc[df["veri"] == veri_adi, "model"].unique():
            tohumlar = sorted(df.loc[(df["veri"] == veri_adi) & (df["model"] == model), "tohum"].unique())
            dogru = {t: tahmin_oku(veri_adi, "dogru", model, t) for t in tohumlar}
            for kurulum in kurulumlar.KURULUMLAR[veri_adi][1:]:
                # İç testte yalnızca test kümesini değiştirmeyen hatalar (Ç3): (b) ve (d), ortak örnekler
                kapsamlar = ["E"] + (["ic"] if kurulum.startswith("b") or kurulum == "d" else [])
                for kapsam in kapsamlar:
                    p_ler, bc = [], []
                    for t in tohumlar:
                        h, d = tahmin_oku(veri_adi, kurulum, model, t), dogru[t]
                        if kapsam == "E":
                            y, t1, t2 = d["y_E"], h["p_E"] >= ESIK, d["p_E"] >= ESIK
                            assert np.array_equal(h["id_E"], d["id_E"])
                        else:
                            ortak, ih, idd = np.intersect1d(h["id_ic"], d["id_ic"], return_indices=True)
                            y, t1, t2 = d["y_ic"][idd], h["p_ic"][ih] >= ESIK, d["p_ic"][idd] >= ESIK
                        p, b, c = metrikler.mcnemar(y, t1.astype(int), t2.astype(int))
                        p_ler.append(p); bc.append((b, c))
                    p_ler = np.array(p_ler)
                    satirlar.append({"veri": veri_adi, "model": model, "kurulum": kurulum, "kapsam": kapsam,
                                     "n_ornek": len(y), "medyan_p": np.median(p_ler),
                                     "anlamli_tohum": int(np.sum(p_ler < 0.05)), "n_tohum": len(p_ler),
                                     "ort_b_yalniz_hatali_dogru": np.mean([x[0] for x in bc]),
                                     "ort_c_yalniz_dogru_dogru": np.mean([x[1] for x in bc]),
                                     "p_degerleri": " ".join(f"{x:.4g}" for x in p_ler)})
    return pd.DataFrame(satirlar)


def bootstrap_tablosu(df):
    """M(·, E) ve Δ_E için %95 güven aralığı; eşleştirilmiş (aynı yeniden örneklemler), metrik = 5 tohum ort."""
    satirlar = []
    for veri_adi in df["veri"].unique():
        for model in df.loc[df["veri"] == veri_adi, "model"].unique():
            tohumlar = sorted(df.loc[(df["veri"] == veri_adi) & (df["model"] == model), "tohum"].unique())
            kosullar = [k for k in kurulumlar.KURULUMLAR[veri_adi]
                        if (TAHMIN / f"{veri_adi}__{k}__{model}__{tohumlar[0]}.npz").exists()]
            y = tahmin_oku(veri_adi, "dogru", model, tohumlar[0])["y_E"]
            vektor = np.vstack([(tahmin_oku(veri_adi, k, model, t)["p_E"] >= ESIK).astype(np.int8)
                                for k in kosullar for t in tohumlar])
            for m in BIRINCIL[veri_adi]:
                if veri_adi == "bist":
                    dag = metrikler.bootstrap_bist(y, vektor, m, B)
                else:
                    dag = metrikler.bootstrap_katmanli(y, vektor, m, B)
                dag = dag.reshape(B, len(kosullar), len(tohumlar)).mean(axis=2)   # tohum ortalaması
                nokta = np.array([np.mean([metrikler.hesapla(y, v, v.astype(float))[m]
                                           for v in vektor[i * len(tohumlar):(i + 1) * len(tohumlar)]])
                                  for i in range(len(kosullar))])
                for i, k in enumerate(kosullar):
                    s = {"veri": veri_adi, "model": model, "kurulum": k, "metrik": m,
                         "M_E": nokta[i], "M_E_alt": np.percentile(dag[:, i], 2.5),
                         "M_E_ust": np.percentile(dag[:, i], 97.5)}
                    if k != "dogru":
                        fark = dag[:, i] - dag[:, 0]
                        s.update({"delta_E": nokta[i] - nokta[0], "delta_E_alt": np.percentile(fark, 2.5),
                                  "delta_E_ust": np.percentile(fark, 97.5)})
                    satirlar.append(s)
    return pd.DataFrame(satirlar)


def walk_forward_tablosu(df):
    wf = df[df["degerlendirme"].str.startswith("wf_")]
    satirlar = []
    for (veri_adi, model), g in wf.groupby(["veri", "model"]):
        for m in BIRINCIL[veri_adi] + ["dengeli_dogruluk", "mcc"]:
            blok = g.groupby("degerlendirme")[m].mean()                  # her blokta tohum ortalaması
            tohum_std = g.groupby("degerlendirme")[m].std(ddof=1).mean()
            s = {"veri": veri_adi, "model": model, "metrik": m,
                 "bloklar_arasi_ort": blok.mean(), "bloklar_arasi_std": blok.std(ddof=1),
                 "blok_ici_tohum_std_ort": tohum_std}
            for k, v in blok.items():
                s[k] = v
            for k, v in g.groupby("degerlendirme")["n_pozitif"].first().items():
                s[f"{k}_n_pozitif"] = v
            for k, v in g.groupby("degerlendirme")["cogunluk_referansi"].first().items():
                s[f"{k}_cogunluk"] = v
            satirlar.append(s)
    return pd.DataFrame(satirlar)


def simulasyon_tablosu(df):
    kapanis = kurulumlar.bist_temel()[0]
    bist = df[(df["veri"] == "bist") & df["degerlendirme"].isin(["ic", "E"])]
    satirlar = []
    for (kurulum, model, tohum), _ in bist.groupby(["kurulum", "model", "tohum"]):
        t = tahmin_oku("bist", kurulum, model, tohum)
        for deg in ("ic", "E"):
            r = simulasyon.gunluk_getiri(kapanis, t[f"id_{deg}"])
            tahmin = (t[f"p_{deg}"] >= ESIK).astype(int)
            for c in simulasyon.MALIYETLER:
                for yorum in ("islem", "cift"):
                    if c == 0 and yorum == "cift":
                        continue
                    s = {"kurulum": kurulum, "model": model, "tohum": tohum, "degerlendirme": deg,
                         "maliyet": c, "yorum": yorum}
                    s.update(simulasyon.simule_et(r, tahmin, c, yorum))
                    satirlar.append(s)
    ham = pd.DataFrame(satirlar)
    ozet = ham.groupby(["kurulum", "model", "degerlendirme", "maliyet", "yorum"], sort=False).agg(
        toplam_getiri=("toplam_getiri", "mean"), toplam_getiri_std=("toplam_getiri", "std"),
        al_tut_getiri=("al_tut_getiri", "mean"), islem_sayisi=("islem_sayisi", "mean"),
        isabet_orani=("isabet_orani", "mean"), sharpe=("sharpe", "mean"),
        maks_dusus=("maks_dusus", "mean")).reset_index()
    return ham, ozet


# ------------------------------------------------------------------ Şekiller

def sekil_bolme():
    _, _, _, b = kurulumlar.bist_temel()
    g = b.gecerli
    _, _, zaman, bf = kurulumlar.fraud_temel()
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 3.6))
    for ax, baslik, parcalar in [
        (axes[0], "BIST 100 (işlem günü)", [
            ("İç eğitim", 0, b.ic_egitim[-1] + 1, "#4C72B0"),
            ("İç test", b.ic_test[0], b.ic_test[-1] + 1, "#55A868"),
            ("Dış test E", b.E[0], b.E[-1] + 1, "#C44E52")]),
        (axes[1], "Kredi kartı (işlem, Time sırası)", [
            ("İç eğitim", 0, bf.ic_egitim[-1] + 1, "#4C72B0"),
            ("İç test", bf.ic_test[0], bf.ic_test[-1] + 1, "#55A868"),
            ("Dış test E", bf.E[0], bf.E[-1] + 1, "#C44E52")])]:
        toplam = parcalar[-1][2]
        for ad, bas, son, renk in parcalar:
            ax.barh(0, son - bas, left=bas, color=renk, height=0.6)
            ax.text((bas + son) / 2, 0, f"{ad}\n{son - bas:,}".replace(",", "."), ha="center", va="center",
                    color="white", fontsize=10)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
        ax.set_xlim(0, toplam); ax.set_yticks([]); ax.set_title(baslik, fontsize=10, loc="left")
        ax.spines[["top", "right", "left"]].set_visible(False)
    axes[0].text(1.0, 1.08, f"Purge: {g[b.ic_test[0] - 1]:%d.%m.%Y} ve {g[b.E[0] - 1]:%d.%m.%Y} (1'er gün)",
                 transform=axes[0].transAxes, ha="right", fontsize=9)
    fig.tight_layout()
    fig.savefig(SEKIL / "sekil5_bolme.png", dpi=200)
    plt.close(fig)


def sekil_raporlanan_gercek(olcu):
    y_E = tahmin_oku("bist", "dogru", "lr", 0)["y_E"]
    referans_E = max(y_E.mean(), 1 - y_E.mean())
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.2))
    for ax, (veri_adi, m) in zip(axes, [("bist", "dogruluk"), ("fraud", "f1")]):
        t = olcu[(olcu["veri"] == veri_adi) & (olcu["metrik"] == m)]
        kosullar = list(kurulumlar.KURULUMLAR[veri_adi])
        x = np.arange(len(kosullar))
        w = 0.13
        for j, model in enumerate(["lr", "rf", "xgb"]):
            tm = t[t["model"] == model].set_index("kurulum")
            rap = [tm["dogru_raporlanan"].iloc[0]] + [tm.loc[k, "raporlanan"] for k in kosullar[1:]]
            ger = [tm["dogru_gercek"].iloc[0]] + [tm.loc[k, "gercek"] for k in kosullar[1:]]
            ax.bar(x + (2 * j - 2.5) * w, rap, w, label=f"{MODEL_AD[model]} raporlanan", alpha=0.95,
                   color=plt.cm.tab10(j))
            ax.bar(x + (2 * j - 1.5) * w, ger, w, label=f"{MODEL_AD[model]} gerçek", alpha=0.45,
                   color=plt.cm.tab10(j), hatch="//")
        ax.set_xticks(x, [AD[k] for k in kosullar], rotation=30, ha="right", fontsize=8)
        ax.set_ylabel("Doğruluk" if m == "dogruluk" else "F1")
        ax.set_title("BIST 100" if veri_adi == "bist" else "Kredi kartı", fontsize=10)
        if veri_adi == "bist":
            ax.axhline(referans_E, color="k", lw=1, ls="--", label="Çoğunluk sınıfı referansı (E)")
        ax.set_ylim(0, 1.04)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
    tut, ad = axes[0].get_legend_handles_labels()
    fig.legend(tut, ad, loc="lower center", ncol=4, fontsize=8.5, frameon=False)
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(SEKIL / "sekil6_raporlanan_gercek.png", dpi=200)
    plt.close(fig)


def sekil_walk_forward(df):
    wf = df[df["degerlendirme"].str.startswith("wf_")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, (veri_adi, m) in zip(axes, [("bist", "dogruluk"), ("fraud", "f1")]):
        g = wf[wf["veri"] == veri_adi]
        for j, model in enumerate(["lr", "rf", "xgb"]):
            gm = g[g["model"] == model].groupby("degerlendirme")[m].agg(["mean", "std"])
            k = [int(s.split("_")[1]) for s in gm.index]
            ax.errorbar(k, gm["mean"], yerr=gm["std"], marker="o", capsize=3, label=MODEL_AD[model])
        ax.set_xlabel("Test bloğu"); ax.set_ylabel("Doğruluk" if m == "dogruluk" else "F1")
        ax.set_title(("BIST 100 (4 × 250 gün)" if veri_adi == "bist" else "Kredi kartı (3 blok)"), fontsize=10)
        ax.set_xticks(sorted({int(s.split("_")[1]) for s in g["degerlendirme"]}))
    axes[0].axhline(0.5, color="grey", lw=0.6, ls=":")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(SEKIL / "sekil7_walk_forward.png", dpi=200)
    plt.close(fig)


def sekil_simulasyon(sim):
    """Üst sıra raporlanan (iç test), alt sıra gerçek (E). Siyah çizgiler aynı dönemin al-tut getirisidir."""
    s = sim[sim["yorum"] == "islem"]
    kosullar = list(kurulumlar.KURULUMLAR["bist"])
    renkler = ("#8db9ec", "#2a78d6", "#14427c")
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.4), sharey="row", sharex=True)
    x = np.arange(len(kosullar))
    for satir, (deg, ad) in enumerate((("ic", "Raporlanan (iç test)"), ("E", "Gerçek (dış test E)"))):
        for ax, model in zip(axes[satir], ["lr", "rf", "xgb"]):
            sm = s[(s["model"] == model) & (s["degerlendirme"] == deg)].set_index(["kurulum", "maliyet"])
            for j, c in enumerate(simulasyon.MALIYETLER):
                ax.bar(x + (j - 1) * 0.27, [sm.loc[(k, c), "toplam_getiri"] for k in kosullar], 0.25,
                       color=renkler[j], label=f"maliyet %{100 * c:.1f}".replace(".", ",") if c else "maliyetsiz")
            ax.hlines([sm.loc[(k, 0.0), "al_tut_getiri"] for k in kosullar], x - 0.42, x + 0.42, color="k", lw=1.4,
                      label="al-tut (aynı dönem, maliyetsiz)")
            ax.axhline(0, color="grey", lw=0.6)
            ax.set_title(f"{MODEL_AD[model]}: {ad}", fontsize=10)
            ax.set_xticks(x, [AD[k] for k in kosullar], rotation=30, ha="right", fontsize=8)
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("−" if v < -1e-9 else "") + f"%{100 * abs(v):,.0f}".replace(",", ".")))
        axes[satir][0].set_ylabel("Toplam getiri")
    tut, ad = axes[0][0].get_legend_handles_labels()
    fig.legend(tut, ad, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(SEKIL / "sekil8_simulasyon.png", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------ Metin özeti

def md_tablo(df: pd.DataFrame) -> str:
    bas = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    return bas + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False))


def ozet_md(df, olcu, mc, ga, wf, sim):
    y = ["# Deney sonuçları özeti", "",
         f"Kaynak: `results/results.csv` ({len(df)} satır), git commit "
         f"{', '.join(f'`{k}` ({n} satır)' for k, n in df['git_commit'].value_counts().items())}. "
         "Değerler 5 tohumun ortalaması ± std'sidir. Raporlanan = hatalı protokolün kendi iç testi; "
         "gerçek = aynı modelin dış test dönemi E'deki başarımı.", ""]
    for veri_adi, m in [("bist", "dogruluk"), ("fraud", "f1")]:
        t = olcu[(olcu["veri"] == veri_adi) & (olcu["metrik"] == m)].copy()
        t["Model"] = t["model"].map(MODEL_AD); t["Kurulum"] = t["kurulum"].map(AD)
        for k in ("delta_R", "delta_E", "yanilsama_payi", "net_yanilsama_payi"):
            t[k] = t.apply(lambda r: f"{r[f'{k}_ort']:+.4f} ± {r[f'{k}_std']:.4f}", axis=1)
        t["Raporlanan"] = t["raporlanan"].round(4); t["Gerçek"] = t["gercek"].round(4)
        y += [f"## {'BIST 100' if veri_adi == 'bist' else 'Kredi kartı'}: {m}", ""]
        d = df[(df["veri"] == veri_adi) & (df["kurulum"] == "dogru")]
        for model in ["lr", "rf", "xgb"]:
            dm = d[d["model"] == model]
            y.append(f"- Doğru kurulum, {MODEL_AD[model]}: raporlanan {ort_std(dm[dm.degerlendirme == 'ic'][m])}, "
                     f"gerçek {ort_std(dm[dm.degerlendirme == 'E'][m])}")
        if veri_adi == "bist":
            e = d[d.degerlendirme == "E"]["cogunluk_referansi"].iloc[0]
            i = d[d.degerlendirme == "ic"]["cogunluk_referansi"].iloc[0]
            y.append(f"- Çoğunluk sınıfı referansı: iç test {i:.4f}, E {e:.4f}")
            p_ic, p_E = ((x["n_pozitif"] / x["n_test"]).iloc[0] for x in (d[d.degerlendirme == k] for k in ("ic", "E")))
            y.append(f"- Her gün yükseliş diyen tahminin F1 referansı: iç test {2 * p_ic / (1 + p_ic):.4f}, "
                     f"E {2 * p_E / (1 + p_E):.4f}. F1 bu tahmini ödüllendirir; tek başına yorumlanmaz.")
            for model in ["lr", "rf", "xgb"]:
                pay = [np.mean([np.mean(tahmin_oku("bist", "dogru", model, t)[f"p_{k}"] >= ESIK) for t in range(5)])
                       for k in ("ic", "E")]
                y.append(f"- {MODEL_AD[model]} doğru kurulumda günlerin iç testte %{100 * pay[0]:.1f}'inde, "
                         f"E'de %{100 * pay[1]:.1f}'inde yükseliş tahmin ediyor.")
        ek = {"dengeli_dogruluk": "Gerçek dengeli doğruluk", "mcc": "Gerçek MCC"} if veri_adi == "bist" else \
            {"pr_auc": "Gerçek PR-AUC", "mcc": "Gerçek MCC"}
        for k, ad in ek.items():
            t[ad] = t.merge(olcu[(olcu["veri"] == veri_adi) & (olcu["metrik"] == k)],
                            on=["model", "kurulum"])["gercek_y"].round(4).to_numpy()
        y += ["", md_tablo(t[["Model", "Kurulum", "Raporlanan", "Gerçek", "delta_R", "delta_E",
                               "yanilsama_payi", "net_yanilsama_payi", *ek.values()]]), ""]
    y += ["## McNemar (kesin; tohumlar eşlenmiş; betimleyici, düzeltmesiz)", "",
          f"{len(mc)} karşılaştırma yapılmıştır ve çoklu karşılaştırma düzeltmesi (Holm) uygulanmamıştır. BIST'te LR "
          "deterministiktir: 5 tohumda anlamlı görünmesi aynı testin beş kez tekrarıdır, ek kanıt değildir.", "",
          md_tablo(mc[["veri", "model", "kurulum", "kapsam", "n_ornek", "medyan_p", "anlamli_tohum"]]
                   .assign(medyan_p=lambda x: x["medyan_p"].map(lambda v: f"{v:.3g}"))), ""]
    g = ga.copy()
    g["M_E (%95 GA)"] = g.apply(lambda r: f"{r.M_E:.4f} [{r.M_E_alt:.4f}, {r.M_E_ust:.4f}]", axis=1)
    g["Δ_E (%95 GA)"] = g.apply(lambda r: "–" if pd.isna(r.get("delta_E")) else
                                f"{r.delta_E:+.4f} [{r.delta_E_alt:+.4f}, {r.delta_E_ust:+.4f}]", axis=1)
    y += [f"## Dış test güven aralıkları (eşleştirilmiş bootstrap, B = {B}; BIST'te blok uzunluğu 7)", "",
          md_tablo(g[["veri", "model", "kurulum", "metrik", "M_E (%95 GA)", "Δ_E (%95 GA)"]]), ""]
    w = wf.copy()
    sutun = [c for c in w.columns if c.startswith("wf_") and c.count("_") == 1]
    y += ["## Walk-forward (doğru kurulum): zamana bağlı değişkenlik", "",
          md_tablo(w[["veri", "model", "metrik", "bloklar_arasi_ort", "bloklar_arasi_std",
                      "blok_ici_tohum_std_ort"] + sutun].round(4)), "",
          "BIST'te blokların çoğunluk sınıfı referansı: " + ", ".join(
              f"{k} {w.loc[w['veri'] == 'bist', f'{k}_cogunluk'].iloc[0]:.3f}" for k in sutun
              if f"{k}_cogunluk" in w and w.loc[w["veri"] == "bist", f"{k}_cogunluk"].notna().any()) +
          ". Bloklar arası doğruluk farkının büyük kısmı bu orandan gelir; dengeli doğruluk ve MCC birlikte okunmalıdır.", ""]
    s = sim[sim["degerlendirme"].isin(["ic", "E"]) & (sim["yorum"] == "islem")]
    s = s[s["kurulum"].isin(["dogru", "a", "b5", "d", "hepsi"])]
    y += ["## Simülasyon (BIST; maliyet alım ve satımda ayrı ayrı; tohum ortalaması)", "",
          md_tablo(s[["kurulum", "model", "degerlendirme", "maliyet", "toplam_getiri", "al_tut_getiri",
                      "islem_sayisi", "isabet_orani", "sharpe", "maks_dusus"]].round(4)), ""]
    (OZET / "OZET.md").write_text("\n".join(y), encoding="utf-8")


def main():
    OZET.mkdir(parents=True, exist_ok=True)
    SEKIL.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SONUC)
    ana = df[df["degerlendirme"].isin(["ic", "E"])]
    ortalama_std(df).to_csv(OZET / "ortalama_std.csv", index=False, float_format="%.6f")
    olcu = sizinti_olculeri(ana)
    olcu.to_csv(OZET / "sizinti_olculeri.csv", index=False, float_format="%.6f")
    mc = mcnemar_tablosu(ana)
    mc.to_csv(OZET / "mcnemar.csv", index=False, float_format="%.6g")
    ga = bootstrap_tablosu(ana)
    ga.to_csv(OZET / "bootstrap_ga.csv", index=False, float_format="%.6f")
    wf = walk_forward_tablosu(df)
    wf.to_csv(OZET / "walk_forward.csv", index=False, float_format="%.6f")
    sim_ham, sim = simulasyon_tablosu(ana)
    sim.to_csv(OZET / "simulasyon.csv", index=False, float_format="%.6f")
    ozet_md(df, olcu, mc, ga, wf, sim)
    sekil_bolme()
    sekil_raporlanan_gercek(olcu)
    if len(wf):
        sekil_walk_forward(df)
    sekil_simulasyon(sim)
    print("Yazıldı:", OZET, SEKIL)


if __name__ == "__main__":
    main()
