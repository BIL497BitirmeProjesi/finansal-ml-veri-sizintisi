"""Alım-satım simülasyonu (PT 6, GB 4, K3; yol haritası 3.7).

Kural: model yükseliş bekliyorsa t kapanışında alınır, t+1 kapanışında satılır; düşüş bekliyorsa işlem yok.
Maliyet c (oransal): "islem" yorumunda alımda ve satımda ayrı ayrı c (işlem yapılan gün başına 2c);
"cift" yorumunda al-sat çifti başına c. Al-tut stratejisi dönem başında bir alım ve dönem sonunda bir satım
yapar: "islem"de iki kez, "cift"te bir kez c.
Varsayım: her "yükseliş" gününde pozisyon ertesi kapanışta kapatılır; ardışık yükseliş günlerinde de yeniden
açılır. Bu yüzden maliyet her işlem gününde düşülür ve etkisi üst sınıra yakındır.
"""
import numpy as np
import pandas as pd

MALIYETLER = (0.0, 0.001, 0.002)
YILLIK_GUN = 252


def gunluk_getiri(kapanis: pd.Series, gunler) -> np.ndarray:
    """t günü için C[t+1] / C[t] − 1."""
    sonraki = kapanis.shift(-1) / kapanis - 1
    return sonraki.loc[pd.to_datetime(gunler)].to_numpy()


def simule_et(r: np.ndarray, tahmin: np.ndarray, c: float, yorum: str = "islem") -> dict:
    al = tahmin == 1
    if yorum == "islem":
        kalan = (1 - c) ** 2          # alım ve satım
    elif yorum == "cift":
        kalan = 1 - c                 # al-sat çifti başına bir kez
    else:
        raise ValueError(yorum)
    strateji = np.where(al, (1 + r) * kalan - 1, 0.0)
    servet = np.cumprod(1 + strateji)
    tepe = np.maximum.accumulate(np.r_[1.0, servet])[1:]
    std = strateji.std(ddof=1)
    return {
        "toplam_getiri": servet[-1] - 1,
        "al_tut_getiri": kalan * np.prod(1 + r) - 1,
        "islem_sayisi": int(al.sum()),
        "isabet_orani": float(np.mean(r[al] > 0)) if al.any() else np.nan,
        "sharpe": float(strateji.mean() / std * np.sqrt(YILLIK_GUN)) if std > 0 else np.nan,
        "maks_dusus": float(np.min(servet / tepe - 1)),
    }
