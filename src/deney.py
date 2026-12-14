"""Deney betiği (yol haritası Bölüm 4, GD 12. hafta: tek komut).

Kullanım:
  python src/deney.py --hepsi                       # bütün koşullar + walk-forward
  python src/deney.py --veri bist --model lr --kurulum dogru b5 --tohum 0 1 2 3 4
  python src/deney.py --veri bist fraud --wf        # yalnızca walk-forward (doğru kurulum)

Çıktılar:
  results/results.csv            uzun biçim, her satır bir (veri, kurulum, model, tohum, değerlendirme)
  results/tahminler/*.npz        iç test ve E tahminleri (McNemar, bootstrap ve simülasyon için; git'e girmez)
"""
import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from imblearn.pipeline import Pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bolme  # noqa: E402
import kurulumlar  # noqa: E402
import metrikler  # noqa: E402
from modeller import MODELLER, model_kur  # noqa: E402
from veri import KOK  # noqa: E402

SONUC = KOK / "results" / "results.csv"
TAHMIN = KOK / "results" / "tahminler"
TOHUMLAR = (0, 1, 2, 3, 4)
ESIK = 0.5
ANAHTAR = ["veri", "kurulum", "model", "tohum", "degerlendirme"]


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=KOK, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "bilinmiyor"


def uydur(h: kurulumlar.Hazirlik, model: str, tohum: int) -> Pipeline:
    return Pipeline(h.adimlar + [("model", model_kur(model, tohum))]).fit(h.X_tr, h.y_tr)


def olasilik(pipe, X) -> np.ndarray:
    return pipe.predict_proba(X)[:, 1]


def satir(veri_adi, kurulum, model, tohum, degerlendirme, y, p, h, n_egitim, sure) -> dict:
    s = {"veri": veri_adi, "kurulum": kurulum, "model": model, "tohum": tohum, "degerlendirme": degerlendirme}
    s.update(metrikler.hesapla(y, (p >= ESIK).astype(int), p))
    s.update({"n_egitim": n_egitim, "n_test": len(y), "n_pozitif": int(y.sum()),
              "n_sentetik_test": h.n_sentetik_test if degerlendirme == "ic" else 0,
              "rastgelelik_kaynagi": kurulumlar.rastgelelik(veri_adi, kurulum, model),
              "sure_sn": round(sure, 1)})
    return s


def _id(a) -> np.ndarray:
    """Tarihler metin dizisi olarak saklanır (pickle gerektirmez)."""
    a = np.asarray(a)
    return a.astype(str) if a.dtype == object else a


def calistir(veri_adi, kurulum, model, tohum, tahmin_yaz=True) -> list[dict]:
    t0 = time.time()
    h = kurulumlar.hazirla(veri_adi, kurulum, tohum)
    pipe = uydur(h, model, tohum)
    p_ic, p_E = olasilik(pipe, h.X_ic), olasilik(pipe, h.X_E)   # aynı model, yeniden eğitim yok (K7)
    sure = time.time() - t0
    if tahmin_yaz:
        TAHMIN.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(TAHMIN / f"{veri_adi}__{kurulum}__{model}__{tohum}.npz",
                            id_ic=_id(h.id_ic), y_ic=h.y_ic, p_ic=p_ic.astype(np.float32),
                            id_E=_id(h.id_E), y_E=h.y_E, p_E=p_E.astype(np.float32))
    return [satir(veri_adi, kurulum, model, tohum, "ic", h.y_ic, p_ic, h, len(h.y_tr), sure),
            satir(veri_adi, kurulum, model, tohum, "E", h.y_E, p_E, h, len(h.y_tr), sure)]


def walk_forward(veri_adi, model, tohum) -> list[dict]:
    if veri_adi == "bist":
        b = kurulumlar.bist_temel()[3]
        bloklar = bolme.walk_forward_bist(b.D)
    else:
        b = kurulumlar.fraud_temel()[3]
        bloklar = bolme.walk_forward_fraud(b.D)
    satirlar = []
    for k, egitim, test in bloklar:
        t0 = time.time()
        h = kurulumlar.hazirla(veri_adi, "dogru", tohum, egitim, test)
        pipe = uydur(h, model, tohum)
        p = olasilik(pipe, h.X_ic)
        s = satir(veri_adi, "dogru", model, tohum, f"wf_{k}", h.y_ic, p, h, len(h.y_tr), time.time() - t0)
        s["dusuk_guven"] = veri_adi == "fraud" and s["n_pozitif"] < bolme.WF_DUSUK_GUVEN
        satirlar.append(s)
    return satirlar


def kaydet(yeni: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(yeni)
    df["git_commit"] = git_commit()
    df["zaman_damgasi"] = datetime.now().isoformat(timespec="seconds")
    if SONUC.exists():
        eski = pd.read_csv(SONUC)
        anahtar_yeni = df[ANAHTAR].astype(str).agg("|".join, axis=1)
        anahtar_eski = eski[ANAHTAR].astype(str).agg("|".join, axis=1)
        df = pd.concat([eski[~anahtar_eski.isin(anahtar_yeni)], df], ignore_index=True)
    sira = {k: i for i, k in enumerate(("ic", "E", "wf_1", "wf_2", "wf_3", "wf_4"))}
    df = df.sort_values(ANAHTAR, key=lambda s: s.map(sira) if s.name == "degerlendirme" else s)
    SONUC.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SONUC, index=False, float_format="%.6f")
    return df


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hepsi", action="store_true")
    ap.add_argument("--veri", nargs="+", default=["bist", "fraud"], choices=["bist", "fraud"])
    ap.add_argument("--kurulum", nargs="+")
    ap.add_argument("--model", nargs="+", default=list(MODELLER), choices=MODELLER)
    ap.add_argument("--tohum", nargs="+", type=int, default=list(TOHUMLAR))
    ap.add_argument("--wf", action="store_true", help="walk-forward (doğru kurulum)")
    a = ap.parse_args(argv)

    for veri_adi in a.veri:
        kosullar = kurulumlar.KURULUMLAR[veri_adi] if (a.hepsi or not a.kurulum) else \
            [k for k in a.kurulum if k in kurulumlar.KURULUMLAR[veri_adi]]
        if a.wf and not a.hepsi and not a.kurulum:
            kosullar = []
        for model in a.model:
            for kurulum in kosullar:
                satirlar = []
                for tohum in a.tohum:
                    satirlar += calistir(veri_adi, kurulum, model, tohum)
                kaydet(satirlar)
                E = [s for s in satirlar if s["degerlendirme"] == "E"]
                ic = [s for s in satirlar if s["degerlendirme"] == "ic"]
                m = "dogruluk" if veri_adi == "bist" else "f1"
                print(f"{veri_adi:5s} {kurulum:7s} {model:3s}  {m} iç={np.mean([s[m] for s in ic]):.4f}"
                      f"  E={np.mean([s[m] for s in E]):.4f}  ({sum(s['sure_sn'] for s in E):.0f} sn)", flush=True)
            if a.hepsi or a.wf:
                satirlar = []
                for tohum in a.tohum:
                    satirlar += walk_forward(veri_adi, model, tohum)
                kaydet(satirlar)
                print(f"{veri_adi:5s} walk-forward {model}: tamam", flush=True)


if __name__ == "__main__":
    main()
