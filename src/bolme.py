"""Rastgele bölme ((a) hatası) ve walk-forward blokları (yol haritası 3.1, 3.6).

Kronolojik D/E ve iç bölme veri.py'de, tarihe bağlı olarak tanımlıdır (K10).
"""
import numpy as np
from sklearn.model_selection import train_test_split

from veri import IC_TEST_ORANI, PURGE

BIST_WF_BLOK = 4
BIST_WF_UZUNLUK = 250
FRAUD_WF_BLOK = 3
FRAUD_WF_ILK_EGITIM = 0.40   # D'nin ilk %40'ı ilk eğitim, kalan %60 üç eşit test bloğu
WF_DUSUK_GUVEN = 30          # blokta 30'dan az dolandırıcılık → "düşük güvenilirlik"


def rastgele_bolme(konumlar: np.ndarray, tohum: int, y=None):
    """(a): D içinde rastgele %80/%20. Dolandırıcılıkta katmanlı (y verilirse)."""
    egitim, test = train_test_split(konumlar, test_size=IC_TEST_ORANI, random_state=tohum,
                                    shuffle=True, stratify=y)
    return np.sort(egitim), np.sort(test)


def walk_forward_bist(D: np.ndarray):
    """Genişleyen pencere: D'nin son 4 × 250 günü test blokları, her bloktan önce 1 gün purge."""
    bloklar = []
    son = len(D)
    for k in range(BIST_WF_BLOK, 0, -1):
        test = D[son - BIST_WF_UZUNLUK: son]
        purge_bas = son - BIST_WF_UZUNLUK - PURGE
        bloklar.append((k, D[:purge_bas], test))
        son = purge_bas
    return sorted(bloklar, key=lambda b: b[0])


def walk_forward_fraud(D: np.ndarray):
    n = len(D)
    ilk = int(n * FRAUD_WF_ILK_EGITIM)
    sinirlar = np.linspace(ilk, n, FRAUD_WF_BLOK + 1).astype(int)
    return [(k + 1, D[: sinirlar[k]], D[sinirlar[k]: sinirlar[k + 1]]) for k in range(FRAUD_WF_BLOK)]
