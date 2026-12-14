"""Doğru kurulum ve hatalı kurulumlar (yol haritası 3.1, K4, K5, K10).

İlke: aynı model, farklı veri akışı. Her hatalı kurulumda yalnızca tek bir tasarım kararı değişir.

  dogru   kronolojik bölme + purge, geriye bakan öznitelik, ölçekleyici (ve SMOTE) yalnızca eğitimde
  a       D içinde rastgele bölme (dolandırıcılıkta katmanlı)
  b5/b10/b20/b_hepsi (BIST)  ilgili SMA'da rolling(n, center=True)
  c (dolandırıcılık)         SMOTE bölmeden önce D'nin tamamına
  d       StandardScaler bölmeden önce D'nin tamamına
  hepsi   BIST: a + b_hepsi + d; dolandırıcılık: a + c + d

Dış test E hiçbir kurulumda eğitimde, ölçekleyici/SMOTE uydurmada ya da iç testte kullanılmaz.
Gerçek başarım, iç eğitimle uydurulan modelin yeniden eğitilmeden E'ye uygulanmasıyla ölçülür (K7).
"""
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

import bolme
import ozellikler
import veri

KURULUMLAR = {
    "bist": ("dogru", "a", "b5", "b10", "b20", "b_hepsi", "d", "hepsi"),
    "fraud": ("dogru", "a", "c", "d", "hepsi"),
}
SMOTE_ORANI = 1.0


@dataclass
class Hazirlik:
    X_tr: np.ndarray
    y_tr: np.ndarray
    X_ic: np.ndarray
    y_ic: np.ndarray
    id_ic: np.ndarray            # BIST: tarih (str); dolandırıcılık: satır no, sentetik örnekler < 0
    X_E: np.ndarray
    y_E: np.ndarray
    id_E: np.ndarray
    adimlar: list = field(default_factory=list)   # modelden önceki Pipeline adımları
    n_sentetik_test: int = 0
    olcek_uyum_satiri: int | None = None          # önceden uydurulan ölçekleyicinin gördüğü satır sayısı
    sentetik_zaman: np.ndarray | None = None      # (c): sentetik örneklere atanan Time


def rastgelelik(veri_adi: str, kurulum: str, model: str) -> str:
    """Bu koşulda tohumla değişen kaynaklar (yol haritası 3.5). (a) ve hepsi'de bölme, (c)'de ise test
    kümesine giren sentetik örnekler değiştiği için iç test kümesi de tohumla değişir."""
    parca = []
    if kurulum in ("a", "hepsi"):
        parca.append("bolme")
    if veri_adi == "fraud":
        parca.append("smote")
    if kurulum == "c":
        parca.append("ic_test")
    if model != "lr":
        parca.append("model")
    return "+".join(parca) or "yok"


def _merkezli(kurulum: str) -> tuple:
    if kurulum in ("b_hepsi", "hepsi"):
        return veri.SMA_PENCERELER
    if kurulum.startswith("b"):
        return (int(kurulum[1:]),)
    return ()


# ------------------------------------------------------------------ BIST

@lru_cache(maxsize=1)
def bist_temel():
    kapanis = veri.bist_yukle()
    y = veri.bist_hedef(kapanis)
    X = ozellikler.bist_oznitelikler(kapanis)            # geriye bakan; seri sonu önemsiz
    gecerli = X.index[X.notna().all(axis=1) & y.notna()]
    return kapanis, y, X, veri.bist_bolme(gecerli)


@lru_cache(maxsize=None)
def _bist_D_oznitelik(merkezli: tuple) -> pd.DataFrame:
    """D öznitelikleri, D'nin son gününde kesilmiş seri üzerinde (E'nin izi D'ye girmez)."""
    kapanis, _, _, b = bist_temel()
    son_D = b.gecerli[b.D[-1]]
    return ozellikler.bist_oznitelikler(kapanis.loc[:son_D], merkezli)


@lru_cache(maxsize=None)
def _bist_E_oznitelik(merkezli: tuple) -> pd.DataFrame:
    kapanis, _, X, b = bist_temel()
    gunler = b.gecerli[b.E]
    XE = X.loc[gunler].copy()
    for n in merkezli:                                    # (b): canlı hesap (K4)
        XE[f"sma{n}"] = ozellikler.merkezli_canli(kapanis, n, gunler)
    return XE


def bist_hazirla(kurulum: str, tohum: int, egitim=None, test=None) -> Hazirlik:
    """egitim/test: walk-forward için doğru kurulumun konumlarını değiştirir."""
    _, y, _, b = bist_temel()
    merkezli = _merkezli(kurulum)
    XD = _bist_D_oznitelik(merkezli)
    XE = _bist_E_oznitelik(merkezli)

    if kurulum in ("a", "hepsi"):
        tr, ic = bolme.rastgele_bolme(b.D, tohum)
    else:
        tr, ic = (b.ic_egitim, b.ic_test) if egitim is None else (egitim, test)

    def secim(konum):
        gunler = b.gecerli[konum]
        Xs = XD.loc[gunler]
        tamam = Xs.notna().all(axis=1).to_numpy()          # (b): D sonundaki tamamlanamayan günler düşer
        gunler = gunler[tamam]
        return XD.loc[gunler].to_numpy(), y.loc[gunler].to_numpy().astype(int), gunler

    X_tr, y_tr, _ = secim(tr)
    X_ic, y_ic, gun_ic = secim(ic)
    X_E, y_E = XE.to_numpy(), y.loc[XE.index].to_numpy().astype(int)

    h = Hazirlik(X_tr, y_tr, X_ic, y_ic, gun_ic.strftime("%Y-%m-%d").to_numpy(),
                 X_E, y_E, XE.index.strftime("%Y-%m-%d").to_numpy())
    if kurulum in ("d", "hepsi"):                           # (d): ölçekleyici D'nin tamamına
        X_D_tum, _, _ = secim(b.D)
        olcek = StandardScaler().fit(X_D_tum)
        h.X_tr, h.X_ic, h.X_E = olcek.transform(h.X_tr), olcek.transform(h.X_ic), olcek.transform(h.X_E)
        h.olcek_uyum_satiri = len(X_D_tum)
    else:
        h.adimlar = [("olcek", StandardScaler())]
    return h


# ------------------------------------------------------------------ Dolandırıcılık

@lru_cache(maxsize=1)
def fraud_temel():
    df = veri.fraud_yukle()
    X = df[veri.FRAUD_OZNITELIKLER].to_numpy()
    y = df["Class"].to_numpy().astype(int)
    return X, y, df["Time"].to_numpy(), veri.fraud_bolme(len(df))


def _smote_D(XD_olcekli, yD, tohum):
    """(c): SMOTE D'nin tamamına (ölçeklenmiş, Time'sız uzayda). fit_resample orijinal satırları başta
    ve sırasıyla bırakır; sonrakiler sentetiktir. Her sentetik örneğe en yakın gerçek dolandırıcılık
    atanır (K5)."""
    Xs, ys = SMOTE(sampling_strategy=SMOTE_ORANI, random_state=tohum).fit_resample(XD_olcekli, yD)
    sentetik = Xs[len(yD):]
    gercek_fraud = np.flatnonzero(yD == 1)
    nn = NearestNeighbors(n_neighbors=1).fit(XD_olcekli[gercek_fraud])
    komsu = gercek_fraud[nn.kneighbors(sentetik, return_distance=False)[:, 0]]
    return sentetik, komsu


def fraud_hazirla(kurulum: str, tohum: int, egitim=None, test=None) -> Hazirlik:
    X, y, zaman, b = fraud_temel()
    D = b.D
    if kurulum == "a":
        tr, ic = bolme.rastgele_bolme(D, tohum, y=y[D])
    else:
        tr, ic = (b.ic_egitim, b.ic_test) if egitim is None else (egitim, test)

    if kurulum in ("dogru", "a"):
        return Hazirlik(X[tr], y[tr], X[ic], y[ic], ic, X[b.E], y[b.E], b.E,
                        adimlar=[("olcek", StandardScaler()),
                                 ("smote", SMOTE(sampling_strategy=SMOTE_ORANI, random_state=tohum))])

    if kurulum == "d":
        olcek = StandardScaler().fit(X[D])
        return Hazirlik(olcek.transform(X[tr]), y[tr], olcek.transform(X[ic]), y[ic], ic,
                        olcek.transform(X[b.E]), y[b.E], b.E,
                        adimlar=[("smote", SMOTE(sampling_strategy=SMOTE_ORANI, random_state=tohum))],
                        olcek_uyum_satiri=len(D))

    if kurulum == "c":
        olcek = StandardScaler().fit(X[tr])              # doğru kurulumdaki gibi: iç eğitimin gerçek satırları
        XD = olcek.transform(X[D])
        sentetik, komsu = _smote_D(XD, y[D], tohum)
        egitimde = komsu < len(tr)                       # komşunun bölümü = sentetiğin bölümü (Time sırası)
        sent_id = -(np.arange(len(sentetik)) + 1)
        X_tr = np.vstack([XD[: len(tr)], sentetik[egitimde]])
        y_tr = np.r_[y[tr], np.ones(egitimde.sum(), dtype=int)]
        X_ic = np.vstack([XD[len(tr):], sentetik[~egitimde]])
        y_ic = np.r_[y[ic], np.ones((~egitimde).sum(), dtype=int)]
        id_ic = np.r_[ic, sent_id[~egitimde]]
        return Hazirlik(X_tr, y_tr, X_ic, y_ic, id_ic, olcek.transform(X[b.E]), y[b.E], b.E,
                        n_sentetik_test=int((~egitimde).sum()), olcek_uyum_satiri=len(tr),
                        sentetik_zaman=zaman[komsu])

    if kurulum == "hepsi":                               # a + c + d
        olcek = StandardScaler().fit(X[D])
        XD = olcek.transform(X[D])
        sentetik, komsu = _smote_D(XD, y[D], tohum)
        X_tum = np.vstack([XD, sentetik])
        y_tum = np.r_[y[D], np.ones(len(sentetik), dtype=int)]
        id_tum = np.r_[D, -(np.arange(len(sentetik)) + 1)]
        tr_k, ic_k = bolme.rastgele_bolme(np.arange(len(y_tum)), tohum, y=y_tum)
        return Hazirlik(X_tum[tr_k], y_tum[tr_k], X_tum[ic_k], y_tum[ic_k], id_tum[ic_k],
                        olcek.transform(X[b.E]), y[b.E], b.E,
                        n_sentetik_test=int((id_tum[ic_k] < 0).sum()), olcek_uyum_satiri=len(D),
                        sentetik_zaman=zaman[komsu])
    raise ValueError(kurulum)


def hazirla(veri_adi: str, kurulum: str, tohum: int, egitim=None, test=None) -> Hazirlik:
    if kurulum not in KURULUMLAR[veri_adi]:
        raise ValueError(f"{veri_adi} için geçersiz kurulum: {kurulum}")
    f = bist_hazirla if veri_adi == "bist" else fraud_hazirla
    return f(kurulum, tohum, egitim, test)
