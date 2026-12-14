"""Yol haritası 3.8'deki otomatik denetimler. Numara yorumları 3.8'deki maddelere karşılık gelir."""
import numpy as np
import pandas as pd
import pytest
from conftest import bist_gerekli, fraud_gerekli

import deney
import kurulumlar
import metrikler
import ozellikler
import simulasyon
import veri
from modeller import model_kur


# ------------------------------------------------------------------ 1. Bölme ve purge

@bist_gerekli
def test_1_bist_bolme_cakismiyor_ve_purge_var():
    b = kurulumlar.bist_temel()[3]
    assert b.ic_egitim.max() + 1 + veri.PURGE == b.ic_test.min()     # arada tam 1 gün
    assert b.D.max() + 1 + veri.PURGE == b.E.min()
    assert len(b.E) == veri.BIST_E_GUN
    assert len(np.intersect1d(b.ic_egitim, b.ic_test)) == 0
    assert b.gecerli.is_monotonic_increasing


@fraud_gerekli
def test_1_fraud_bolme_kronolojik():
    X, y, zaman, b = kurulumlar.fraud_temel()
    assert np.all(np.diff(zaman) >= 0)
    assert zaman[b.ic_egitim].max() <= zaman[b.ic_test].min() <= zaman[b.E].min()
    assert len(b.E) == len(y) - int(len(y) * (1 - veri.FRAUD_E_ORANI))


# ------------------------------------------------------------------ 2. Gelecek bilgisi (doğru kurulum)

@bist_gerekli
@pytest.mark.parametrize("k", [100, 1000, 2000])
def test_2_dogru_oznitelik_gelecege_bakmiyor(k):
    kapanis = kurulumlar.bist_temel()[0]
    X0 = ozellikler.bist_oznitelikler(kapanis)
    bozuk = kapanis.copy()
    bozuk.iloc[k + 1:] *= 1.5                                # t+1 ve sonrası değişir
    X1 = ozellikler.bist_oznitelikler(bozuk)
    pd.testing.assert_frame_equal(X0.iloc[: k + 1], X1.iloc[: k + 1])


@bist_gerekli
def test_2_merkezli_oznitelik_gelecege_bakiyor():
    """Hatalı kurulumda test beklenen yerde başarısız olur (başarı ölçütü 2)."""
    kapanis = kurulumlar.bist_temel()[0]
    k = 1000
    bozuk = kapanis.copy()
    bozuk.iloc[k + 1:] *= 1.5
    X0 = ozellikler.bist_oznitelikler(kapanis, (5,))
    X1 = ozellikler.bist_oznitelikler(bozuk, (5,))
    assert not np.isclose(X0["sma5"].iloc[k], X1["sma5"].iloc[k])


# ------------------------------------------------------------------ 3. Ölçekleyici ve SMOTE yalnızca eğitimde

@bist_gerekli
def test_3_bist_olcek_yalniz_egitimde():
    h = kurulumlar.hazirla("bist", "dogru", 0)
    pipe = deney.uydur(h, "lr", 0)
    olcek = pipe.named_steps["olcek"]
    assert olcek.n_samples_seen_ == len(h.y_tr)
    np.testing.assert_allclose(olcek.mean_, h.X_tr.mean(axis=0))
    hd = kurulumlar.hazirla("bist", "d", 0)
    assert hd.olcek_uyum_satiri > len(hd.y_tr)                # (d): beklenen yerde sızıntı


@fraud_gerekli
def test_3_fraud_olcek_ve_smote_yalniz_egitimde():
    h = kurulumlar.hazirla("fraud", "dogru", 0)
    pipe = deney.uydur(h, "lr", 0)
    assert pipe.named_steps["olcek"].n_samples_seen_ == len(h.y_tr)   # ölçekleyici SMOTE'tan önce, gerçek satırlar
    assert [a for a, _ in pipe.steps] == ["olcek", "smote", "model"]
    assert h.n_sentetik_test == 0 and np.all(h.id_ic >= 0)
    hd = kurulumlar.hazirla("fraud", "d", 0)
    assert hd.olcek_uyum_satiri == len(kurulumlar.fraud_temel()[3].D)


# ------------------------------------------------------------------ 4. E izole

@bist_gerekli
@pytest.mark.parametrize("kurulum", kurulumlar.KURULUMLAR["bist"])
def test_4_bist_E_ic_kumelerde_yok(kurulum):
    h = kurulumlar.hazirla("bist", kurulum, 0)
    assert len(np.intersect1d(h.id_ic, h.id_E)) == 0
    assert h.id_ic.max() < h.id_E.min()                       # (a) dahil, her şey E'den önce


@bist_gerekli
def test_4_D_oznitelikleri_E_fiyatindan_etkilenmiyor():
    kapanis, _, _, b = kurulumlar.bist_temel()
    son_D = b.gecerli[b.D[-1]]
    bozuk = kapanis.copy()
    bozuk.loc[bozuk.index > son_D] *= 1.3
    for merkezli in [(), (5, 10, 20)]:
        X0 = ozellikler.bist_oznitelikler(kapanis.loc[:son_D], merkezli)
        X1 = ozellikler.bist_oznitelikler(bozuk.loc[:son_D], merkezli)
        pd.testing.assert_frame_equal(X0, X1)
    # Kesilmeseydi (b)'nin D sonundaki değerleri E fiyatını görürdü:
    X_kesilmemis = ozellikler.bist_oznitelikler(bozuk, (20,)).loc[:son_D]
    X_dogru = ozellikler.bist_oznitelikler(kapanis.loc[:son_D], (20,))
    assert X_dogru["sma20"].iloc[-9:].isna().all() and X_kesilmemis["sma20"].iloc[-9:].notna().all()


@fraud_gerekli
@pytest.mark.parametrize("kurulum", kurulumlar.KURULUMLAR["fraud"])
def test_4_fraud_E_ic_kumelerde_yok(kurulum):
    h = kurulumlar.hazirla("fraud", kurulum, 0)
    b = kurulumlar.fraud_temel()[3]
    assert len(np.intersect1d(h.id_ic, b.E)) == 0
    assert len(h.y_E) == len(b.E)


# ------------------------------------------------------------------ 5. Tekrar üretilebilirlik

@bist_gerekli
@pytest.mark.parametrize("model", ["lr", "rf", "xgb"])
def test_5_ayni_tohum_ayni_sonuc(model):
    a = deney.calistir("bist", "a", model, 3, tahmin_yaz=False)
    b = deney.calistir("bist", "a", model, 3, tahmin_yaz=False)
    for s1, s2 in zip(a, b):
        s1.pop("sure_sn"); s2.pop("sure_sn")
        assert s1 == s2


def test_5_xgb_is_parcacigi_sayisindan_bagimsiz():
    """subsample < 1 iken XGBoost iş parçacığı sayısına göre farklı sonuç verir; tek iş parçacığı şart."""
    assert model_kur("xgb", 0).get_params()["n_jobs"] == 1


# ------------------------------------------------------------------ 6. (b) pencere aralıkları

@pytest.mark.parametrize("n, aralik", [(5, (-2, 2)), (10, (-5, 4)), (20, (-10, 9))])
def test_6_merkezli_pencere_araligi(n, aralik):
    assert ozellikler.gelecek_araligi(n) == aralik


# ------------------------------------------------------------------ 7. Gerçek başarımda yeniden eğitim yok

@bist_gerekli
def test_7_gercek_basarim_ayni_modelle(monkeypatch):
    cagri = []
    asil = deney.uydur

    def sayan(h, model, tohum):
        cagri.append(len(h.y_tr))
        return asil(h, model, tohum)

    monkeypatch.setattr(deney, "uydur", sayan)
    satirlar = deney.calistir("bist", "b5", "lr", 0, tahmin_yaz=False)
    h = kurulumlar.hazirla("bist", "b5", 0)
    assert cagri == [len(h.y_tr)]                             # tek uydurma, yalnızca iç eğitimle
    assert {s["n_egitim"] for s in satirlar} == {len(h.y_tr)}


# ------------------------------------------------------------------ 8. (c) sentetik zaman

@fraud_gerekli
def test_8_sentetik_zaman_D_icinde():
    _, _, zaman, b = kurulumlar.fraud_temel()
    h = kurulumlar.hazirla("fraud", "c", 0)
    assert h.sentetik_zaman is not None and len(h.sentetik_zaman) > 0
    assert zaman[b.D].min() <= h.sentetik_zaman.min() and h.sentetik_zaman.max() <= zaman[b.D].max()
    assert h.n_sentetik_test == int((h.id_ic < 0).sum()) > 0


# ------------------------------------------------------------------ 9. Canlı hesap

@bist_gerekli
@pytest.mark.parametrize("n, gun", [(5, 3), (10, 6), (20, 11)])
def test_9_canli_merkezli_son_gunlerin_ortalamasi(n, gun):
    kapanis, _, _, b = kurulumlar.bist_temel()
    gunler = b.gecerli[b.E][:20]
    canli = ozellikler.merkezli_canli(kapanis, n, gunler)
    beklenen = (kapanis / kapanis.rolling(gun).mean() - 1).loc[gunler]
    np.testing.assert_allclose(canli.to_numpy(), beklenen.to_numpy())


# ------------------------------------------------------------------ 10. LR determinizmi, SMOTE predict'te yok

@bist_gerekli
def test_10_lr_tohumdan_bagimsiz():
    h = kurulumlar.hazirla("bist", "dogru", 0)
    p = [deney.olasilik(deney.uydur(h, "lr", t), h.X_E) for t in (0, 4)]
    np.testing.assert_array_equal(p[0], p[1])


def test_10_smote_yalniz_fit_sirasinda():
    from imblearn.over_sampling import SMOTE
    from imblearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 4)); y = (rng.random(500) < 0.05).astype(int)
    pipe = Pipeline([("olcek", StandardScaler()), ("smote", SMOTE(random_state=0)),
                     ("model", model_kur("lr", 0))]).fit(X, y)
    assert pipe.named_steps["olcek"].n_samples_seen_ == 500
    assert pipe.predict(X[:37]).shape == (37,)


# ------------------------------------------------------------------ Simülasyon maliyeti

def test_simulasyon_maliyeti():
    """Her gün yükseliş: 3 ayrı al-sat. Al-tut: tek alım ve tek satım."""
    r, c = np.array([0.02, -0.01, 0.03]), 0.002
    brut = np.prod(1 + r)
    for yorum, kalan in (("islem", (1 - c) ** 2), ("cift", 1 - c)):
        s = simulasyon.simule_et(r, np.ones(3, int), c, yorum)
        assert s["toplam_getiri"] == pytest.approx(brut * kalan ** 3 - 1)
        assert s["al_tut_getiri"] == pytest.approx(brut * kalan - 1)
    assert simulasyon.simule_et(r, np.zeros(3, int), c)["toplam_getiri"] == 0


# ------------------------------------------------------------------ İstatistik yardımcıları

def test_mcnemar_ve_blok_uzunlugu():
    y = np.array([1, 0, 1, 1, 0])
    assert metrikler.mcnemar(y, y, y)[0] == 1.0               # b + c = 0
    assert metrikler.blok_uzunlugu(250) == 7
    p, b, c = metrikler.mcnemar(np.ones(15, int), np.r_[np.ones(3), np.zeros(12)].astype(int),
                                np.r_[np.zeros(3), np.ones(12)].astype(int))
    assert (b, c) == (3, 12) and abs(p - 0.0352) < 1e-3


def test_katmanli_bootstrap_ortalama_tutarli():
    rng = np.random.default_rng(1)
    y = (rng.random(5000) < 0.02).astype(int)
    t = np.where(rng.random(5000) < 0.8, y, 1 - y)
    dagilim = metrikler.bootstrap_katmanli(y, t[None, :], "f1", B=2000)
    gercek = metrikler.hesapla(y, t, t.astype(float))["f1"]
    assert abs(dagilim.mean() - gercek) < 0.01
