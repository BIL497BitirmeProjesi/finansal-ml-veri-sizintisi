# Finansal Makine Öğrenmesinde Veri Sızıntısının Ölçülmesi

**Measuring Data Leakage in Financial Machine Learning: A Comparison of Flawed and Correct Experimental Setups**

İstanbul Medeniyet Üniversitesi, Bilgisayar Mühendisliği. BIL497/BIL498 Bitirme Projesi (2026–2027)

| Öğrenci No | Ad Soyad |
|---|---|
| 21120205711 | Yağızhan Can |
| 24120205080 | Furkan Topçu |

**Danışman:** Dr. Öğr. Üyesi Tamer Uçar

## Proje hakkında

Finansal ML çalışmalarında sık yapılan dört tasarım hatasının model başarımını ne kadar yapay olarak şişirdiği kontrollü deneylerle ölçülür. İlke: **aynı model, farklı veri akışı**. Her hatalı kurulumda yalnızca tek bir tasarım kararı değişir.

| Kod | Hata | Doğrusu |
|---|---|---|
| (a) | Zaman serisini karıştırıp rastgele bölmek | Kronolojik bölme + 1 gün purge |
| (b5), (b10), (b20) | Özniteliklerde gelecek bilgisi (`rolling(n, center=True)`) | Yalnızca geçmişe bakan `rolling(n)` |
| (c) | SMOTE'u bölmeden önce tüm veriye uygulamak | SMOTE yalnızca eğitimde, `imblearn` Pipeline içinde |
| (d) | Ölçekleyiciyi bölmeden önce tüm veriye uydurmak | StandardScaler yalnızca eğitimde |

"Hepsi" kurulumu hataları birlikte uygular (BIST: a + b + d, kredi kartı: a + c + d).

**Bölme düzeni.** Bütün kurulumlar aynı **dış test dönemini (E)** paylaşır: BIST'te son 250 işlem günü (01.10.2025 – 30.09.2026), kredi kartında son %20 (56.962 işlem). E hiçbir kurulumda eğitimde, ölçekleyici/SMOTE uydurmada ya da iç testte kullanılmaz. Hatalar yalnızca geliştirme kümesi D içinde yapılır. Her kurulum için iki başarım raporlanır:

- **Raporlanan başarım:** hatalı protokolün kendi iç testinde bildirdiği başarım.
- **Gerçek başarım:** aynı modelin, yeniden eğitilmeden E'de gösterdiği başarım.

**Veri setleri:** BIST 100 (XU100.IS, yfinance, 03.10.2016 → 01.10.2026, 2.500 işlem günü) ve ULB Kredi Kartı Dolandırıcılığı (Kaggle).
**Modeller:** Lojistik Regresyon, Random Forest, XGBoost; ayarlar önceden sabit, eşik 0,5. XGBoost tek iş parçacığıyla çalıştırılır, çünkü satır örneklemesi iş parçacığı sayısına göre değişir. Her deney 5 tohumla (0–4) tekrarlanır.

**Durum.** Güz döneminde altyapı kuruldu ve pilot deneyle sınandı ([`results/pilot/PILOT.md`](results/pilot/PILOT.md)). Ardından bütün koşullar çalıştırıldı; [`results/ozet/OZET.md`](results/ozet/OZET.md) altındaki değerler ön sonuçtur ve bahar döneminde sağlamlık analizleriyle doğrulanacaktır.

Ayrıntılı tasarım ve kararlar: [`docs/yol_haritasi.md`](docs/yol_haritasi.md).

## Klasör yapısı

```
data/
  raw/          ham veri (git'e girmez, bkz. data/README.md)
  processed/    işlenmiş veri (git'e girmez)
notebooks/      keşifsel analiz defterleri (01_veri_inceleme.ipynb ...)
src/            deney kodu
  veri.py         yükleme, D/E ve iç bölme (tarihe bağlı)
  ozellikler.py   BIST öznitelikleri, merkezlenmiş varyant ve canlı hesap
  bolme.py        rastgele bölme, walk-forward blokları
  kurulumlar.py   doğru kurulum ve hatalı kurulumlar
  modeller.py     LR / RF / XGBoost sabit ayarları
  metrikler.py    metrikler, McNemar, bootstrap
  simulasyon.py   maliyet parametreli al-sat simülasyonu
  deney.py        tek komutla bütün deneyler → results/results.csv
  ozet.py         tablolar, istatistikler, şekiller → results/ozet/, results/sekiller/
  pilot.py        pilot deney (BIST, LR, doğru + b5/b10/b20) → results/pilot/
tests/          sızıntı denetimleri (pytest)
results/        eda/, pilot/ (PILOT.md), results.csv, ozet/ (tablolar ve OZET.md), sekiller/
docs/           öneri formu, raporlar, literatür notları
```

## Kurulum

```bash
git clone https://github.com/BIL497BitirmeProjesi/finansal-ml-veri-sizintisi.git
cd finansal-ml-veri-sizintisi
py -3.10 -m venv .venv      # Python 3.10
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Google Colab'da ilk hücre: `!pip install -q -r requirements.txt`

## Çalıştırma

```bash
python src/veri_indir.py bist     # data/raw/xu100.csv dosyasını indirir, SHA-256 yazdırır
python src/veri_indir.py fraud    # data/raw/creditcard.csv dosyasını doğrular (indirme: data/README.md)
python src/eda.py                 # results/eda/ altına veri keşfi tablolarını ve grafiklerini yazar

python -m pytest -q tests         # sızıntı denetimleri
python src/deney.py --hepsi       # bütün deneyler (12 çekirdekte yaklaşık 1,5 saat, 32 iş parçacığında yaklaşık yarım saat; en uzun süren RF'nin kredi kartı koşuları)
python src/ozet.py                # results/ozet/ ve results/sekiller/ altına tablo, istatistik ve şekiller
python src/pilot.py               # results/pilot/ altına pilot deneyin tabloları ve şekilleri
```

Tek bir koşul için örnek: `python src/deney.py --veri bist --model lr --kurulum dogru b5 --tohum 0 1 2 3 4`.
`results/results.csv` her satırda veri, kurulum, model, tohum ve değerlendirme (`ic`, `E`, `wf_k`) ile metrikleri, örnek sayılarını, değişen rastgelelik kaynağını ve git commit'ini tutar. Ham tahminler `results/tahminler/` altına yazılır ve repoya girmez.

Aynı veri analizi `notebooks/01_veri_inceleme.ipynb` defterinde çıktılarıyla birlikte durur.

## Çalışma düzeni

- `main` dalı her zaman çalışır durumda tutulur.
- Her iş için ayrı dal açılır (ör. `veri-inceleme`, `dogru-kurulum`), iş bitince `main` dalına birleştirilir (tercihen Pull Request ile).
- Ham veri, API anahtarları (`kaggle.json`) ve `.venv` repoya **yüklenmez**.

## Takvim

| Teslim | Tarih |
|---|---|
| Öneri formu | 27 Ekim 2026 (26 Ekim'de teslim edildi, `docs/oneri_formu/`) |
| Gelişme raporu | 20 Kasım 2026 (`docs/raporlar/BIL497_Gonderim2_Can_Topcu.pdf`) |
| Dönem sonu raporu | 18 Aralık 2026 (`docs/raporlar/BIL497_Gonderim3_Can_Topcu.pdf`) |
