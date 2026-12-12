"""Metrikler, McNemar ve bootstrap (yol haritası 3.4, K8).

Birincil: fiyat → doğruluk, F1, çoğunluk sınıfı referansı; dolandırıcılık → kesinlik, duyarlılık, F1.
İkincil: dengeli doğruluk, ROC-AUC, PR-AUC, MCC.
"""
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             f1_score, matthews_corrcoef, precision_score, recall_score, roc_auc_score)

METRIKLER = ("dogruluk", "f1", "kesinlik", "duyarlilik", "dengeli_dogruluk", "roc_auc", "pr_auc", "mcc",
             "cogunluk_referansi")


def hesapla(y, tahmin, olasilik) -> dict:
    tek_sinif = len(np.unique(y)) < 2
    p = float(np.mean(y))
    return {
        "dogruluk": accuracy_score(y, tahmin),
        "f1": f1_score(y, tahmin, zero_division=0),
        "kesinlik": precision_score(y, tahmin, zero_division=0),
        "duyarlilik": recall_score(y, tahmin, zero_division=0),
        "dengeli_dogruluk": balanced_accuracy_score(y, tahmin),
        "roc_auc": np.nan if tek_sinif else roc_auc_score(y, olasilik),
        "pr_auc": np.nan if tek_sinif else average_precision_score(y, olasilik),
        "mcc": matthews_corrcoef(y, tahmin),
        "cogunluk_referansi": max(p, 1 - p),
    }


def mcnemar(y, tahmin_1, tahmin_2) -> tuple[float, int, int]:
    """Kesin (binom) McNemar. b: yalnızca 1. model doğru, c: yalnızca 2. model doğru.
    b + c = 0 ise p = 1 (uyumsuz çift yok)."""
    d1, d2 = tahmin_1 == y, tahmin_2 == y
    b, c = int(np.sum(d1 & ~d2)), int(np.sum(~d1 & d2))
    p = 1.0 if b + c == 0 else binomtest(b, b + c, 0.5).pvalue
    return p, b, c


# ------------------------------------------------------------------ Bootstrap

def blok_uzunlugu(n: int) -> int:
    """l = ⌈n^(1/3)⌉, önceden sabit (E için 250 → 7)."""
    return int(np.ceil(n ** (1 / 3) - 1e-12))


def blok_bootstrap_indeksleri(n: int, B: int, rng) -> np.ndarray:
    """Hareketli blok bootstrap (Künsch 1989): uzunluğu l olan bloklar yerine koyarak seçilir."""
    l = blok_uzunlugu(n)
    k = int(np.ceil(n / l))
    baslar = rng.integers(0, n - l + 1, size=(B, k))
    return (baslar[:, :, None] + np.arange(l)).reshape(B, -1)[:, :n]


def _ikili_metrik(ad, tp, fp, fn, tn):
    with np.errstate(divide="ignore", invalid="ignore"):
        if ad == "dogruluk":
            return (tp + tn) / (tp + fp + fn + tn)
        if ad == "kesinlik":
            return np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        if ad == "duyarlilik":
            return np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        if ad == "f1":
            return np.where(2 * tp + fp + fn > 0, 2 * tp / (2 * tp + fp + fn), 0.0)
    raise ValueError(ad)


def bootstrap_bist(y, tahminler: np.ndarray, metrik: str, B: int, tohum: int = 0) -> np.ndarray:
    """tahminler: (vektör sayısı, n). Her yeniden örneklemde her vektörün metriği döner: (B, vektör)."""
    rng = np.random.default_rng(tohum)
    idx = blok_bootstrap_indeksleri(len(y), B, rng)
    yy = y[idx]                                           # (B, n)
    sonuc = np.empty((B, tahminler.shape[0]))
    for j, t in enumerate(tahminler):
        tt = t[idx]
        tp = np.sum((tt == 1) & (yy == 1), 1); fp = np.sum((tt == 1) & (yy == 0), 1)
        fn = np.sum((tt == 0) & (yy == 1), 1); tn = np.sum((tt == 0) & (yy == 0), 1)
        sonuc[:, j] = _ikili_metrik(metrik, tp, fp, fn, tn)
    return sonuc


def bootstrap_katmanli(y, tahminler: np.ndarray, metrik: str, B: int, tohum: int = 0) -> np.ndarray:
    """Sınıfa göre katmanlı bootstrap. Satırlar, bütün tahmin vektörlerindeki ortak örüntülerine göre
    gruplanır; her sınıfta örüntü sayıları çok terimli dağılımdan çekilir (indeks örneklemeye denk)."""
    rng = np.random.default_rng(tohum)
    sonuc = np.zeros((B, tahminler.shape[0], 4))          # tp, fp, fn, tn
    for sinif in (0, 1):
        m = y == sinif
        oruntu, sayi = np.unique(tahminler[:, m].T, axis=0, return_counts=True)
        cekilis = rng.multinomial(m.sum(), sayi / sayi.sum(), size=B)   # (B, örüntü)
        for j in range(tahminler.shape[0]):
            pozitif = cekilis @ (oruntu[:, j] == 1)
            negatif = cekilis @ (oruntu[:, j] == 0)
            if sinif == 1:
                sonuc[:, j, 0] += pozitif; sonuc[:, j, 2] += negatif
            else:
                sonuc[:, j, 1] += pozitif; sonuc[:, j, 3] += negatif
    return _ikili_metrik(metrik, *[sonuc[:, :, i] for i in range(4)])
