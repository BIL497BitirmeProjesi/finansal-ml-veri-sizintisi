"""Veri yükleme ve tarihe bağlı bölme düzeni (yol haritası Bölüm 2, K1, K10).

Bütün kurulumlar buradaki kesim noktalarını kullanır. Hatalı kurulumlar bu kümelerden
yalnızca satır düşürebilir; oranları yeniden hesaplamaz.
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "data" / "raw"

BIST_E_GUN = 250        # dış test: son 250 işlem günü (danışman önerisi)
FRAUD_E_ORANI = 0.20    # dış test: son %20 (K1)
IC_TEST_ORANI = 0.20    # D içindeki kronolojik iç test
PURGE = 1               # hedef t+1'e baktığı için 1 günlük purge (yalnızca BIST)
SMA_PENCERELER = (5, 10, 20)
GETIRI_GECIKMELERI = (1, 2, 3, 5)
FRAUD_OZNITELIKLER = [f"V{i}" for i in range(1, 29)] + ["logAmount"]


@dataclass(frozen=True)
class Bolme:
    """Konumsal (iloc) indeksler; hepsi doğru kurulumun geçerli satırları üzerinde tanımlıdır."""
    gecerli: pd.Index      # öznitelik ve hedefi tanımlı bütün satırların etiketleri (tarih / satır no)
    D: np.ndarray          # geliştirme kümesi (purge hariç)
    ic_egitim: np.ndarray
    ic_test: np.ndarray
    E: np.ndarray          # dış test


def bist_yukle(yol: Path = HAM / "xu100.csv") -> pd.Series:
    df = pd.read_csv(yol, index_col=0, parse_dates=True).sort_index()
    kapanis = df["Close"].dropna().astype(float)
    kapanis.index.name = "tarih"
    return kapanis


def fraud_yukle(yol: Path = HAM / "creditcard.csv") -> pd.DataFrame:
    df = pd.read_csv(yol)
    df = df.sort_values("Time", kind="stable").reset_index(drop=True)
    df["logAmount"] = np.log1p(df["Amount"])  # K9: satır bazlı, veriden öğrenmez
    return df


def bist_hedef(kapanis: pd.Series) -> pd.Series:
    """Hedef: Close[t+1] > Close[t]. Son günün hedefi yoktur (NaN)."""
    sonraki = kapanis.shift(-1)
    return (sonraki > kapanis).astype(float).where(sonraki.notna())


def bist_bolme(gecerli: pd.Index) -> Bolme:
    """gecerli: doğru kurulumda öznitelik ve hedefi tanımlı tarihler (sıralı)."""
    n = len(gecerli)
    E = np.arange(n - BIST_E_GUN, n)
    D = np.arange(0, n - BIST_E_GUN - PURGE)            # E'den önceki 1 gün atılır
    n_egitim = int(len(D) * (1 - IC_TEST_ORANI))
    ic_egitim = D[:n_egitim]
    ic_test = D[n_egitim + PURGE:]                         # iç bölmede de 1 gün purge
    return Bolme(gecerli, D, ic_egitim, ic_test, E)


def fraud_bolme(n: int) -> Bolme:
    """İşlemler arasında etiket ufku yok; purge gerekmez (yol haritası Bölüm 2)."""
    e_bas = int(n * (1 - FRAUD_E_ORANI))
    D = np.arange(0, e_bas)
    E = np.arange(e_bas, n)
    n_egitim = int(len(D) * (1 - IC_TEST_ORANI))
    return Bolme(pd.RangeIndex(n), D, D[:n_egitim], D[n_egitim:], E)
