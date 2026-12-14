"""BIST 100 öznitelikleri (yol haritası 3.1, 3.2, K4).

- r1, r2, r3, r5: günlük log getirinin 1, 2, 3 ve 5 gün gecikmeli değerleri.
  r1 = log(C[t] / C[t-1]) (t gününde bilinen en son getiri), rk = r1'in k-1 gün öncesi.
- sma5, sma10, sma20: Close / SMA(n) - 1.
  Doğru kurulumda SMA geriye bakar: rolling(n).
  (b) hatasında seçilen pencerelerde rolling(n, center=True) kullanılır (gelecek bilgisi).
"""
import numpy as np
import pandas as pd

from veri import GETIRI_GECIKMELERI, SMA_PENCERELER

SUTUNLAR = [f"r{k}" for k in GETIRI_GECIKMELERI] + [f"sma{n}" for n in SMA_PENCERELER]


def bist_oznitelikler(kapanis: pd.Series, merkezli: tuple = ()) -> pd.DataFrame:
    """Verilen seri üzerinde öznitelikler. Seri nerede kesildiyse hesap oraya kadar olan veriyi görür."""
    r = np.log(kapanis / kapanis.shift(1))
    X = pd.DataFrame(index=kapanis.index)
    for k in GETIRI_GECIKMELERI:
        X[f"r{k}"] = r.shift(k - 1)
    for n in SMA_PENCERELER:
        sma = kapanis.rolling(n, center=n in merkezli).mean()
        X[f"sma{n}"] = kapanis / sma - 1
    return X[SUTUNLAR]


def merkezli_canli(kapanis: pd.Series, n: int, gunler: pd.Index) -> pd.Series:
    """(b) modelinin canlı ortamda görebileceği değer (K4): her t günü için seri t'de kesilir ve
    aynı formül (center=True, min_periods=1) uygulanır. Eğitim–kullanım uyumsuzluğunu ölçer."""
    konum = kapanis.index.get_indexer(gunler)
    degerler = []
    for i in konum:
        kesik = kapanis.iloc[: i + 1]
        sma = kesik.iloc[-(n + 1):].rolling(n, center=True, min_periods=1).mean().iloc[-1]
        degerler.append(kesik.iloc[-1] / sma - 1)
    return pd.Series(degerler, index=gunler, name=f"sma{n}")


def gelecek_araligi(n: int) -> tuple[int, int]:
    """rolling(n, center=True) penceresinin t'ye göre en geri ve en ileri günü (pandas davranışı)."""
    s = pd.Series(np.zeros(4 * n + 1))
    orta = 2 * n
    kapsanan = []
    for k in range(len(s)):
        s[:] = 0.0
        s.iloc[k] = 1.0
        if s.rolling(n, center=True).mean().iloc[orta] > 0:
            kapsanan.append(k - orta)
    return min(kapsanan), max(kapsanan)
