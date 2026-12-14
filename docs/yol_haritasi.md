# Yol haritası: dönem sonu raporu (18.12.2026) ve bahar dönemi

> **Çerçeve (14.12.2026, tek geçerli tanım).** Tasarım kararlarının (K1–K10) tamamı kodda uygulandı ve bütün koşullar çalıştırıldı. Dönem sonu raporunda sonuçlar iki düzeyde verilir:
>
> 1. **Pilot, altyapı doğrulaması olarak:** BIST 100, Lojistik Regresyon, doğru kurulum ve (b) hatası. GB 3 gereği 5, 10 ve 20 günlük pencereler ayrı ayrı gösterilir. Walk-forward ve maliyet duyarlılığı da pilotta verilir.
> 2. **Bütün koşullar, "ön sonuç" olarak:** kısa tablolarla ve geçmiş zamanla; bahar döneminde sağlamlık analizleriyle doğrulanacağı belirtilerek (5.3).
>
> Yapılmış iş gizlenmez, yapılmamış iş yapıldı diye yazılmaz (GD zaman kuralı). Bu çerçeveyle çelişen eski ifadeler 14.12.2026'da güncellendi; 5.2 arşivdir.

Hazırlanma: 11.12.2026. Bu belge üç kaynağı tek planda birleştirir ve aralarındaki çelişkileri çözer:

| Kısaltma | Kaynak | Bağlayıcılık |
|---|---|---|
| **PT** | Proje 6 tanım belgesi ("Finansal Makine Öğrenmesi Çalışmalarında Veri Sızıntısının Model Başarımına Etkisinin Ölçülmesi") | Projenin kapsamı ve teslim edilecekleri |
| **GB** | Danışmanın gelişme raporuna bireysel geri bildirimi (4 madde) | Deney tasarımında zorunlu değişiklikler |
| **GD** | Genel duyurular: dönem takvimi (13.10.2026) ve rapor biçim kuralları | Haftalık çıktılar, rapor ve teslim kuralları |

**Öncelik sırası (çelişki olursa):**

1. **GB**: deney tasarımında esastır. Projeye özel, en yeni ve doğrudan bize yazılmış değerlendirmedir.
2. **GD biçim kuralları**: GB ile çelişmez, olduğu gibi uygulanır.
3. **GD haftalık takvim**: alt sınırdır. Teslim edilmesi gereken asgari çıktıları belirler, GB'nin istediğini sınırlamaz.
4. **PT**: kapsamı belirler. GB bir şey eklediğinde (ör. maliyet duyarlılığı) GB geçerlidir. PT'nin ana tanımı yine de taban çizgisi olarak raporlanır.

Temel ilke değişmez: **aynı model, farklı veri akışı**. Her hatalı kurulumda yalnızca tek bir tasarım kararı değişir.

---

## 1. Çelişkiler ve çözümleri

| # | Çelişki | Çözüm |
|---|---|---|
| Ç1 | PT 6: "İşlem maliyetleri dikkate alınmayacaktır." GB 4: %0,1 ve %0,2 maliyet duyarlılığı istiyor. | Ana sonuç PT'ye uygun olarak **maliyetsiz** verilir. %0,1 ve %0,2, **duyarlılık analizi** olarak ayrı satır ve grafikte gösterilir. İkisi birlikte karşılanır. |
| Ç2 | PT 5: şişme = hatalı başarım − doğru başarım. GB 1: (a) ve (c)'de test kümesi değiştiği için bu fark tek başına yanıltıcı. | Üç ölçü raporlanır (bkz. 3.4). PT'nin "şişme miktarı" adı Δ_R olarak korunur. Δ_E ve yanılsama payı GB 1 için eklenir. |
| Ç3 | Gelişme raporu: "eşleştirilmiş karşılaştırmalar için McNemar". GB 1: farklı test kümelerinde uygulanamaz. | McNemar yalnızca **aynı örneklerin** tahmin edildiği karşılaştırmalarda uygulanır: (i) dış test döneminde **bütün** kurulumlar, (ii) iç testte yalnızca (b) ve (d) ile doğru kurulum (ortak tarihler üzerinde). (a) ve (c)'nin iç testinde uygulanmaz. |
| Ç4 | PT 5: 5 tohum, ortalama ± std. GB 2: tohumun etkisi koşula göre farklı, std'ler doğrudan karşılaştırılamaz. | 5 tohum korunur. Her koşul için "değişen rastgelelik kaynağı" tablosu eklenir (bkz. 3.5). Doğru kurulumun zamana bağlı değişkenliği **walk-forward** ile ayrıca ölçülür. |
| Ç5 | PT 1b: "basit hareketli ortalamalar" (pencere belirtilmemiş). GB 3: (b) etkisi 5, 10 ve 20 gün için ayrı ayrı gösterilmeli. | Öznitelikler: SMA(5), SMA(10), SMA(20). (b) hatası her pencere için ayrı koşul olarak (b5, b10, b20) ve üçü birlikte uygulanır. |
| Ç6 | PT 5 metrikleri: dolandırıcılıkta kesinlik, duyarlılık, F1; fiyatta doğruluk, F1. Gelişme raporu PR-AUC, MCC, ROC-AUC ve dengeli doğruluk da ekliyor. | PT metrikleri **birincil** metrik olur, tablolarda önce bunlar yer alır. Diğerleri ikincil (ek tablo) olarak tutulur. Fiyatta çoğunluk sınıfı referansı her tabloda verilir. |
| Ç7 | GD: bu dönemin hedefi altyapı ve pilot, tüm deneyler baharda. GB'nin istekleri tam deney gerektiriyor. | Altyapı bütün koşullarda çalıştırıldı. Raporda pilot "altyapı doğrulaması", bütün koşullar "ön sonuç" olarak verilir (bkz. baştaki çerçeve). Sağlamlık analizleri ve ayrıntılı yorum bahara bırakılır. |
| Ç8 | PT 7: tarih çakışması betiği isteğe bağlı. Gelişme raporu bunu taahhüt etmiş. | Betik bu dönem birim testi olarak yazılır (`tests/`), kontrol listesi baharda tamamlanır. |
| Ç9 | Gelişme raporundaki "blok bootstrap" iddiasının kaynağı yoktu. | Künsch (1989) yayıncı sayfasından doğrulandı ve referans listesine eklenir (bkz. 6). |

---

## 2. Veri bölme düzeni (GB 1'in çekirdeği)

Bütün kurulumlar aynı **dış test dönemini (E)** paylaşır. E'yi hiçbir kurulum eğitimde, ölçekleyici veya SMOTE uydurmada, iç testte ya da hiperparametre seçiminde görmez. Böylece E üzerinde bütün kurulumların tahminleri aynı örneklere ait olur ve McNemar testi geçerli hâle gelir.

```
BIST 100 (2.500 işlem günü, ilk ~20 gün pencere nedeniyle düşer)
|<------------------ geliştirme (D) ~2.229 gün ------------------>|p|<-- E: son 250 işlem günü -->|
|<-------- iç eğitim %80 -------->|p|<---- iç test %20 ---->|        (p = 1 günlük purge)

Kredi kartı (284.807 işlem, 48 saat, Time'a göre sıralı)
|<------------- D: ilk %80 (417 dolandırıcılık) ------------->|<-- E: son %20, 56.962 işlem, 75 dolandırıcılık -->|
|<------ iç eğitim %80 ------>|<------ iç test %20 ------>|
```

- **BIST'te E = son 250 işlem günü**, danışmanın önerisi. Hedef t+1 kapanışına baktığı için D'nin son günü E'nin ilk kapanışını görür. Bu yüzden D ile E arasında ve iç bölmede **1 günlük purge** yapılır [6].
- **Kredi kartında E = son %20.** Son %10 alınsaydı E'deki dolandırıcılık sayısı yarıya inerdi ve güven aralıkları anlamsızlaşırdı. Son %20 ayrıca gelişme raporundaki Şekil 4 kesimiyle aynı. İşlemler arasında etiket ufku olmadığı için purge gerekmez, bu raporda açıkça yazılır.
- Hatalı kurulumlar hatalarını **yalnızca D içinde** yapar. "Tüm veri" ifadesi D anlamına gelir, çünkü E gerçek hayatta henüz gelmemiş geleceği temsil eder.
- **Gerçek başarım, yeniden eğitim yapılmadan ölçülür.** Her kurulumun kendi protokolüyle (iç eğitim kümesinde) uydurduğu model **aynen** E'ye uygulanır. Model D'nin tamamıyla yeniden eğitilmez. Yeniden eğitilseydi (a) ile doğru kurulum aynı veriyle eğitilmiş olur ve ölçülmek istenen hata ortadan kalkardı.
- **E'nin hiçbir izi D'ye girmez.** Öznitelikler, özellikle (b)'deki merkezlenmiş ortalama, D'nin son gününde **kesilmiş seri** üzerinde hesaplanır. Aksi hâlde D'nin son günlerindeki öznitelikler E fiyatlarını içerirdi. Bunu bir birim testi denetler (3.8, madde 4).
- **Sayımlar (`src/eda.py`, `results/eda/`).** Yükseliş oranı: iç test %51,5, E %50,8. Dolandırıcılık: iç eğitim 365, iç test 52, E 75; walk-forward bloklarında 52, 102 ve 52. Tam tekrar eden 1.081 satırın (Time dahil) hiçbiri kronolojik sınırı aşmıyor; rastgele bölmede ise iç testteki ortalama 255 satırın eşi eğitimde kalıyor. Time dışında özdeş satırlardan 1.251 grup kronolojik sınırı aşıyor; E'de olup D'de eşi bulunan 1.722 satırın hiçbiri dolandırıcılık değil.

---

## 3. Deney tasarımı (PT + GB)

### 3.1 Kurulumlar

| Kod | Veri | D içindeki bölme | Öznitelik | Ölçekleme | Dengeleme |
|---|---|---|---|---|---|
| **Doğru** | İkisi | Kronolojik %80/%20 + purge | Geçmişe bakan `rolling(n)` | Pipeline içinde, yalnızca eğitimde | Yalnızca dolandırıcılıkta, Pipeline içinde SMOTE [8, 9]; sıra **StandardScaler → SMOTE → model** (ölçekleyici yalnızca gerçek eğitim satırlarına uydurulur, SMOTE ölçeklenmiş uzayda çalışır), `sampling_strategy=1.0` (1:1), önceden sabit |
| (a) | İkisi | **Rastgele** %80/%20 (dolandırıcılıkta katmanlı) | Doğru | Doğru | Doğru |
| (b5), (b10), (b20), (b-hepsi) | BIST | Doğru | **`rolling(n, center=True)`** (ilgili pencerede) | Doğru | – |
| (c) | Dolandırıcılık | Doğru | Doğru | Doğru | **SMOTE, bölmeden önce D'nin tamamına** |
| (d) | İkisi | Doğru | Doğru | **StandardScaler, bölmeden önce D'nin tamamına** | Doğru |
| Hepsi | BIST: a+b+d, dolandırıcılık: a+c+d | | | | |

Hatalı kurulumlarda tasarım gereği ince ama kritik ayrıntılar:

- **(b) pencereleri.** pandas `rolling(n, center=True)` çift pencerelerde simetrik değildir. Aralıklar pandas 2.3.3 ile **doğrulandı** (bkz. 3.9): n=5 için t−2…t+2 (2 gelecek gün), n=10 için t−5…t+4 (4 gelecek gün), n=20 için t−10…t+9 (9 gelecek gün). Kodda bir birim testi bu aralıkları korur; Bölüm 5'teki tabloya yazılır. Üç pencerenin hepsinde t+1 kapanışı, yani hedef bilgisi, özniteliğe girer (GB 3).
- **(b) ve D'nin son günleri.** D'nin sonunda kesilmiş seride merkezlenmiş pencere tamamlanamaz: `min_periods` verilmediğinde son 2, 4 ve 9 gün NaN olur (doğrulandı). Bu satırlar (b) kurulumunda D'den düşürülür. Bu yüzden (b)'nin iç testi doğru kurulumunkinden birkaç gün kısadır; iç testteki karşılaştırmalar (McNemar dahil) **ortak tarihler** üzerinde yapılır.
- **(b) ve gerçek değerlendirme.** Merkezlenmiş ortalama canlı ortamda hesaplanamaz, çünkü geleceğe ihtiyaç duyar. (b) modeli E'de değerlendirilirken öznitelik, her t günü için **yalnızca t'ye kadar olan veriyle** aynı formülle hesaplanır (`center=True`, `min_periods=1`, seri t'de kesilir). Bu hesap fiilen daha kısa, geriye bakan bir ortalamaya dönüşür: n=5'te son 3 günün, n=10'da son 6 günün, n=20'de son 11 günün ortalaması (doğrulandı). Dolayısıyla ölçülen şey, sızıntılı öznitelikle eğitilen modelin canlıda **eğitim–kullanım uyumsuzluğuyla** (train/serve skew) karşılaşmasıdır. Rapor bunu açıkça bu adla yazar. Baharda ikinci bir varyant da raporlanır: t'de hesaplanabilen en son tam merkezli değer (n=5 için t−2'deki değer).
- **Bölme tarihe bağlıdır.** Bütün kurulumlar doğru kurulumun tarih (dolandırıcılıkta Time) indeksini ve tarihle sabitlenmiş kesim noktalarını (D/E sınırı, iç bölme sınırı, purge günü) kullanır. Hatalı bir kurulum bu tarihlerin yalnızca alt kümesinden satır düşürebilir (ör. (b20)'de NaN olan günler); %80/%20 oranı kalan satırlar üzerinde yeniden hesaplanmaz. Böylece iç eğitim ve iç test dönemleri kurulumlar arasında kaymaz.
- **(c) ve kronolojik konum.** SMOTE, doğru kurulumdakiyle **aynı öznitelik uzayında** (Time olmadan, ölçeklenmiş) ve aynı ayarla (`sampling_strategy=1.0`) çalışır. Zaman kesimi sabit olduğu için ölçekleyici, doğru kurulumdaki gibi **iç eğitimdeki gerçek satırlara** uydurulur ve D bununla dönüştürülür. Tek fark, SMOTE'un uygulandığı yerdir: bölmeden önce D'nin tamamı. Sentetik örneğin zaman bilgisi yoktur. Bu yüzden ona, öznitelik uzayındaki **en yakın gerçek dolandırıcılığın Time değeri** atanır ve kronolojik bölme bu zamana göre yapılır. Böylece "tek karar değişir" ilkesi korunur. Test kümesine giren sentetik örneklerin sayısı da raporlanır (GB 1).
- **(d) dolandırıcılıkta.** Ölçekleyici D'deki gerçek satırların tamamına uydurulur, ardından Pipeline'daki SMOTE yalnızca iç eğitimde çalışır. Doğru kurulumda da ölçekleyici gerçek satırlara (yalnızca iç eğitim) uydurulduğu için tek değişen, iç testin ölçekleyiciye girmesidir. (Önceki SMOTE → Scaler sırası, (d)'de ölçekleyicinin SMOTE'suz veriye uydurulmasını da değiştirdiği için bırakıldı; ikinci inceleme, 11. bölüm.)
- **(d) ağaç modellerinde.** Ağaç modelleri ölçekten etkilenmez. BIST'te (d) hiçbir modelin hiçbir tahminini değiştirmedi. Kredi kartında ise etki küçük ama sıfır değildir: ölçekleyici farklı satırlara uydurulduğunda SMOTE'un komşu seçimi ve dolayısıyla sentetik örnekler değişir. Bu mekanizma raporun 5. bölümünde yazılır.

### 3.2 Öznitelikler ve hedef (PT 1b)

**BIST 100**
- Hedef: `Close[t+1] > Close[t]`
- Öznitelikler: 1, 2, 3 ve 5 günlük log getiri gecikmeleri; `Close / SMA(n) − 1`, burada n ∈ {5, 10, 20}
- Hacim kullanılmaz, gelişme raporunda yazıldığı gibi.

**Kredi kartı**
- Hedef: `Class`
- Öznitelikler: V1–V28 ve **`log(1 + Amount)`** (K9). Time öznitelik değildir; yalnızca sıralama ve bölme için kullanılır (gelişme raporuyla aynı).
- **Gerekçe (K9).** Amount çok sağa çarpıktır (gelişme raporu Tablo 3). Standartlaştırma çarpıklığı gidermez: birkaç çok büyük tutar, ölçeklenmiş uzayda SMOTE'un komşu aramasını ve LR katsayısını yine domine eder. Ham ölçekte bu etkinin ne kadar güçlü olduğu sentetik veriyle gösterildi (3.9, madde 7). `log(1 + x)` satır bazlıdır ve hiçbir şeyi veriden öğrenmez. Bu yüzden sızıntı yaratmaz ve bütün kurulumlarda aynıdır. Gelişme raporundaki "Amount" ifadesi bu dönüşümle güncellenir ve gerekçesi Bölüm 5'te yazılır.

### 3.3 Modeller (PT 4)

Hiperparametreler önceden sabitlenir, test verisine bakılarak ayar yapılmaz ve karar eşiği 0,5'tir.

- **LR:** `max_iter=1000`, `C=1.0`
- **RF:** `n_estimators=300`, `random_state=tohum`
- **XGBoost:** `n_estimators=300`, `max_depth=4`, `learning_rate=0.1`, `subsample=0.8`, `colsample_bytree=0.8`, `tree_method="hist"`, CPU, `random_state=tohum`, `n_jobs=1`

> Not (12.12.2026): `subsample < 1` iken XGBoost'un satır örneklemesi iş parçacığı sayısına bağlıdır. `n_jobs=-1` ile 12 ve 32 iş parçacıklı iki bilgisayarda aynı tohum farklı sonuç verdi (BIST'te en çok 4,8 puan). `n_jobs=1` sabitlendi ve XGBoost sonuçları yeniden üretildi. LR ve RF sonuçları iki bilgisayarda da aynıdır.

> Not: `subsample` ve `colsample_bytree` için 0,8, gradyan artırmada yaygın kullanılan bir ön ayardır ve sonuçlara bakılmadan, önceden sabitlenmiştir. Raporda bu şekilde gerekçelendirilir. Rastgelelik tablosunda (3.5) şu da yazılır: varsayılan ayarlar (1,0) kullanılsaydı XGBoost'ta tohum hiçbir şeyi değiştirmez ve std = 0 çıkardı.

### 3.4 Metrikler ve şişme ölçüleri (PT 5 + GB 1)

- **Birincil metrikler.** Fiyat: doğruluk, F1, çoğunluk sınıfı referansı. Dolandırıcılık: kesinlik, duyarlılık, F1.
- **İkincil metrikler.** Dengeli doğruluk, ROC-AUC, PR-AUC [12], MCC.
- **Terimler, danışmanın kelimeleriyle:** **raporlanan başarım** = hatalı protokolün kendi test kümesinde bildirdiği başarım; **gerçek başarım** = aynı modelin E'deki başarımı. Raporda ve tablolarda bu iki ad aynen kullanılır, Δ simgeleri yalnızca kısaltmadır.
- **Δ_R (raporlanan şişme, PT'deki "şişme miktarı").** M(hatalı, kendi iç testi) − M(doğru, kendi iç testi)
- **Δ_E (gerçek fark).** M(hatalı, E) − M(doğru, E)
- **Yanılsama payı.** M(hatalı, kendi iç testi) − M(hatalı, E).
- **Net yanılsama payı.** Yanılsama payı(hatalı) − yanılsama payı(doğru) = Δ_R − Δ_E. Bu ölçü gereklidir, çünkü doğru kurulumda da iç test ile E arasında zamana bağlı bir fark vardır. Örneğin dolandırıcılıkta E günün farklı saatlerini kapsar. Sızıntıya ait kısım ancak bu farktan arındırılarak gösterilir.
- **Bilinen karışma etkisi (sınırlılık).** (a)'da rastgele bölme, modelin D'nin son günlerini de görerek eğitilmesini sağlar. Doğru kurulumun eğitimi ise E'den yaklaşık 446 gün önce biter. Bu yüzden Δ_E'nin bir kısmı sızıntıdan değil, eğitim verisinin daha güncel olmasından gelebilir. Raporda bu sınırlılık olarak yazılır.
- **İstatistik.**
  - 5 tohum için ortalama ± std.
  - %95 güven aralığı yalnızca **E'de tanımlı ölçüler** için verilir: M(·, E) ve Δ_E. Eşleştirilmiş bootstrap kullanılır: iki kurulum için aynı yeniden örneklem indeksleri alınır ve her örneklemde metrik, 5 tohumun tahminlerinden hesaplanan metriklerin ortalamasıdır. Fiyatta blok bootstrap [14] kullanılır; blok uzunluğu önceden sabitlenir: l = ⌈n^(1/3)⌉, E için 250^(1/3) ≈ 6,3 → **l = 7** (sonuçlar görülmeden seçilen sezgisel bir ön ayardır; farklı blok uzunluklarına duyarlılık baharda incelenir). Dolandırıcılıkta bootstrap sınıfa göre katmanlıdır. Δ_R ve yanılsama payı yalnızca tohumlar üzerinden ortalama ± std ile verilir.
  - McNemar [13], yalnızca Ç3'teki karşılaştırmalarda. Kesin (binom) sürümü kullanılır: uyumsuz çiftler b ve c ise p = `scipy.stats.binomtest(b, b + c, 0.5)`. Kesin sürüm her örneklem büyüklüğünde geçerlidir, bu yüzden ayrıca `statsmodels` gerekmez. Uyumsuz çift yoksa (b + c = 0; ör. ağaçlarda (d)) p = 1 yazılır ve "uyumsuz çift yok" notu düşülür. Tohumlar eşlenir (hatalı tohum i ile doğru tohum i). Her tohum için p değeri hesaplanır; **medyan p** ve 5 tohumun kaçında p < 0,05 olduğu raporlanır. Medyan p bir test istatistiği değil, betimleyici bir özettir; raporda "betimleyici, düzeltmesiz" diye yazılır. Bu kural sonuçlar görülmeden önce sabitlenmiştir. Deterministik LR'de (BIST) 5 p değeri özdeştir: "5/5 tohumda anlamlı" aynı testin beş kez tekrarıdır, ek kanıt değildir. Çoklu karşılaştırma için Holm düzeltmesi baharda uygulanır.

### 3.5 Rastgelelik kaynağı tablosu (GB 2)

| Koşul | Bölme | LR | RF / XGB | SMOTE |
|---|---|---|---|---|
| Doğru (BIST) | Sabit | Deterministik → **std = 0** | Tohumla değişir | – |
| Doğru (dolandırıcılık) | Sabit | Yalnızca SMOTE üzerinden değişir | Tohumla değişir | Tohumla değişir |
| (a) | **Tohumla değişir** | Bölme üzerinden değişir | Bölme ve model | Tohumla değişir (dolandırıcılık) |
| (b), (d) | Sabit | Deterministik (BIST) | Tohumla değişir | – / doğruyla aynı |
| (c) | Sabit zaman kesimi, ama sentetik örnekler tohumla değişir; **iç test kümesi de tohumla değişir** (CSV'de `ic_test`) | SMOTE üzerinden | Tohumla değişir | Tohumla değişir |
| (d) (dolandırıcılık) | Sabit | SMOTE üzerinden değişir | Tohumla değişir | Tohumla değişir |
| Hepsi | **Tohumla değişir** ((a) içerdiği için) | Bölme (ve dolandırıcılıkta SMOTE) üzerinden | Bölme ve model | Tohumla değişir (dolandırıcılık) |

- Bu bilgi `results.csv`'de `rastgelelik_kaynagi` sütununda tutulur. Dönem sonu raporundaki Tablo 13 bu sütunla karşılaştırılarak yazıldı; BIST satırı pilot sonuçlarıyla (LR std = 0) doğrulandı.
- Bahar için ek bir ayrıştırma yapılır: (a)'da bölme tohumu sabit tutulup model tohumu değiştirilir, sonra tersi yapılır.

### 3.6 Walk-forward (GB 2)

- **BIST:** D içinde genişleyen pencere kullanılır. İlk eğitim ~1.225 gün (4 purge günü düşüldükten sonra), ardından **4 test bloğu × 250 gün**, her blok öncesinde 1 günlük purge [6, Bölüm 12.2]. Kesin gün sayıları kod tarafından Tablo 4'e yazılır. Doğru kurulum için bloklar arası ortalama ± std, "zamana bağlı değişkenlik" olarak raporlanır. Bu değer tohum değişkenliğinden ayrı tutulur.
- **Dolandırıcılık:** D içinde 3 blok denenir. Bir blokta (iç test dahil) 30'dan az dolandırıcılık kalırsa sonuç "düşük güvenilirlik" olarak işaretlenir. Veri 48 saat olduğu için bu bir sınırlılıktır.

### 3.7 Alım-satım simülasyonu (PT 6 + GB 4)

- **Kural (PT 6, birebir):** Model yükseliş bekliyorsa t kapanışında alınır, t+1 kapanışında satılır. Düşüş bekliyorsa işlem yapılmaz.
- **Maliyet:** c ∈ {0 (ana sonuç), %0,1, %0,2}. "İşlem" tek bir alım ya da tek bir satım olarak tanımlanır (piyasadaki yaygın komisyon tanımı). Bu yüzden işlem yapılan her gün **2c** maliyetle sonuçlanır. Okuma farkı sonucu değiştirebileceği için, "al-sat çifti başına c" yorumu ek bir satırda verilir. **Al-tut stratejisine de** dönem başındaki alımda ve dönem sonundaki satımda c uygulanır; karşılaştırma ancak böyle adil olur.
- **Değerlendirme dönemi:** **Raporlanan** (her kurulumun kendi iç testi) ve **gerçek** (E'deki aynı 250 gün) simülasyon yan yana verilir. PT'nin göstermek istediği, sızıntılı modelin kâğıt üzerinde ne kadar kazandırıyormuş gibi göründüğü ile gerçekte ne kazandırdığı arasındaki farktır. Her BIST hatası için en az LR ve XGB kullanılır; RF/XGB'de 5 tohumun ortalama getirisi raporlanır. (a)'nın iç testi bitişik bir dönem değildir, bu yüzden aynı günlerdeki al-tut ile karşılaştırılır ve bu not edilir.
- **Çıktılar:** Toplam getiri, al-tut getirisi, işlem sayısı ve isabet oranı (PT). İkincil olarak Sharpe oranı ve maksimum düşüş.

### 3.8 Otomatik denetimler (PT 7 + taahhüt)

`tests/` altında pytest ile:

1. Eğitim ve test tarihleri çakışmıyor, purge uygulanmış.
2. Doğru kurulumda hiçbir öznitelik `Close[t+1]` değiştirildiğinde değişmiyor (gelecek bilgisi testi).
3. Ölçekleyici ve SMOTE yalnızca eğitim indeksleriyle `fit` ediliyor.
4. E, hiçbir kurulumun eğitim veya iç test indeksinde yok. D'deki hiçbir öznitelik, (b) dahil, E fiyatı değiştirildiğinde değişmiyor.
5. Aynı tohumla iki çalıştırma aynı `results.csv`'yi üretiyor (`git_commit` ve zaman damgası sütunları hariç).
6. (b)'nin gelecek gün aralıkları (n = 5, 10, 20) 3.1'deki tabloyla aynı.
7. Gerçek başarım, iç eğitimle uydurulmuş modelin kendisiyle ölçülüyor; yeniden eğitim yok.
8. (c)'de sentetik örneklerin her birine bir Time değeri atanmış ve bu değer D'nin zaman aralığında.
9. (b)'nin canlı hesabı: seri t'de kesildiğinde değer son 3 / 6 / 11 günün ortalaması.
10. BIST'te LR iki farklı tohumla özdeş tahmin veriyor (std = 0'ın kaynağı); Pipeline'da SMOTE `predict` sırasında çalışmıyor.

**Durum (12.12.2026):** On maddenin tamamı yazıldı (`tests/test_sizinti.py`; maliyet ve XGBoost denetimleriyle birlikte 39 test) ve geçiyor.

### 3.9 Kütüphane davranışlarının doğrulanması (11.12.2026)

Tasarımın dayandığı varsayımlar, `requirements.txt`'deki sabit sürümlerle (Python 3.10.11, pandas 2.3.3, numpy 2.2.6, scikit-learn 1.7.2, imbalanced-learn 0.14.2, xgboost 3.2.0, scipy 1.15.3) sentetik veri üzerinde denendi. Proje verisi kullanılmadı.

| # | Varsayım | Sonuç |
|---|---|---|
| 1 | `rolling(n, center=True)` aralıkları: n=5 → t−2…t+2, n=10 → t−5…t+4, n=20 → t−10…t+9 | ✔ Doğru |
| 2 | Seri t'de kesilince `min_periods=1` ile değer son 3 / 6 / 11 günün ortalaması; `min_periods` olmadan son 2 / 4 / 9 gün NaN | ✔ Doğru |
| 3 | XGBoost'ta `subsample = colsample_bytree = 1,0` iken tohum tahminleri değiştirmiyor; 0,8 iken değiştiriyor; aynı tohum her iki durumda da aynı sonucu veriyor | ✔ Doğru (K2'nin gerekçesi) |
| 4 | LR (lbfgs) tohumdan bağımsız, deterministik | ✔ Doğru (BIST'te LR std = 0) |
| 5 | RF, `n_jobs=-1` ile aynı tohumda iki çalıştırmada özdeş | ✔ Doğru |
| 6 | imblearn Pipeline'da SMOTE yalnızca `fit` sırasında çalışıyor, `predict` örnek sayısını değiştirmiyor; `fit_resample` orijinal satırları başta ve sırasıyla bırakıyor | ✔ Doğru (K5'te sentetik satırların ayırt edilmesi buna dayanır) |
| 7 | Ölçeklenmemiş, çarpık Amount SMOTE komşularını domine ediyor mu? | **Evet**: komşuların %96'sı Amount'a göre belirleniyor; `log(1 + Amount)` ile %34 → K9 ve Scaler → SMOTE sırası |
| 8 | Kesin McNemar scipy ile hesaplanabiliyor | ✔ Doğru; ancak b + c = 0 iken `binomtest` hata veriyor (ikinci inceleme) → bu durumda p = 1 yazılır |

Doğrulama betiği proje kodu değildir; kodlama başladığında 1, 2, 4 ve 6. maddeler `tests/` altında birim testine dönüştürülür (3.8'de 6, 9 ve 10. maddeler).

---

## 4. Kod düzeni (12. hafta: tek komut)

```
src/
  veri.py          yükleme, sıralama, D/E ayrımı
  ozellikler.py    getiri gecikmeleri, SMA(5/10/20), merkezlenmiş varyant, canlı (kesilmiş) hesap
  bolme.py         kronolojik+purge, rastgele, walk-forward
  kurulumlar.py    doğru, a, b5/b10/b20/b-hepsi, c, d, hepsi → (X_tr, y_tr, X_te, y_te, E, pipeline)
  modeller.py      LR / RF / XGB sabit ayarlar
  metrikler.py     birincil + ikincil, Δ_R, Δ_E, yanılsama payı, bootstrap, McNemar
  simulasyon.py    maliyet parametreli al-sat
  deney.py         python src/deney.py --hepsi | --veri bist --model lr --kurulum dogru --tohum 0 1 2 3 4
  ozet.py          ortalama ± std tabloları, şekiller → results/
tests/             3.8'deki denetimler
results/results.csv   uzun biçim: veri, kurulum (pencere adın içinde: b5/b10/b20), model, tohum, degerlendirme(ic/E/wf_k),
                      metrikler, n_test, n_pozitif, n_sentetik_test, rastgelelik_kaynagi,
                      git_commit, zaman_damgasi
results/ozet/simulasyon.csv   maliyet düzeyine göre simülasyon (results.csv'deki tahminlerden)
```

**Ortam.** Python 3.10 (`py -3.10 -m venv .venv`), `requirements.txt`'deki sabit sürümler. `pytest` dosyada yok; `pytest==9.2.0` olarak eklenir. Bu makinede ortam 11.12.2026'da kuruldu ve sürümler doğrulandı.

README güncellenir: kurulum, veri indirme, `deney.py` komutları, çıktıların yeri (GD: "GitHub deposunda güncel kod ve kodun nasıl çalıştırılacağını anlatan bir README"). README'deki eski "tek %80/%20 bölme" anlatımı D/E düzenine göre değiştirilir. Yerelde kalan `data/README.md.new` dosyası silinir. BIST verisi yeniden indirilirse SHA-256 özeti 18.11.2026'daki değerle karşılaştırılır; farklıysa bu durum raporda not edilir.

---

## 5. Haftalık takvime uyum

### 5.1 Güz dönemi durumu (GD takvimi)

| Hafta | GD'nin istediği | Durum (12.12.2026) |
|---|---|---|
| 5–10 | Depo, görev dağılımı, literatür, veri, EDA, gelişme raporu | Tamam |
| 11 | Kronolojik bölme, ön işleme yalnızca eğitimde (Pipeline), tek modelle ilk sonuç | Tamam, gecikmeli (12.12.2026) |
| 12 | Tek komutla çalışan betik: tohumlar, ortalama ± std, CSV | Tamam, gecikmeli (12.12.2026): `deney.py`, `ozet.py`, `results.csv` |
| 13 | Pilot (1 veri, 1 model, 1 koşul); bahar planı; başarı ölçütleri; rapora başlama | Tamam (12.12.2026): `pilot.py`, `results/pilot/PILOT.md`. Pilotun tek hata türü (b)'dir; GB 3 gereği 5, 10 ve 20 günlük pencereler ayrı ayrı verilir. |
| 14 | Dönem sonu raporu, 18.12.2026 23:59 | `docs/raporlar/BIL497_Gonderim3_Can_Topcu.pdf` |

### 5.2 Günlük plan (arşiv, 11.12.2026)

İşler planlanandan erken, 12.12.2026'da bitti. Plan kayıt için bırakıldı.

| Gün | İş | Sorumlu |
|---|---|---|
| Cu 11.12 | Ortam kurulumu (Python 3.10, sabit sürümler, GitHub CLI; **yapıldı**). Yol haritasının Yağızhan tarafından onaylanması, `main`'e birleştirilmesi. | Furkan; Yağızhan onaylar |
| Ct 12.12 | Veri indirme (BIST betikle, kredi kartı Kaggle'dan elle, oturum gerekir) ve SHA-256 karşılaştırması; 2. bölümdeki sayımlar. `veri.py` (D/E), `ozellikler.py`, `bolme.py` ve testleri. | Furkan (BIST), Yağızhan (dolandırıcılık) |
| Pz 13.12 | `kurulumlar.py` (doğru), iki veri setinde LR ile ilk sonuç (11. hafta çıktısı). Paralel olarak, kod gerektirmeyen rapor düzeltmeleri: Bölüm 1–3 (kaynak cümleleri, birinci şahıs, bölüm adları). | İkisi, kendi hattında |
| Pt 14.12 | `deney.py` tohum döngüsü, `results.csv`, ortalama ± std (12. hafta çıktısı). | Furkan: betik. Yağızhan: testler ve inceleme. |
| Sa 15.12 | Pilot: BIST, LR, doğru + (b5), iç test ve E (13. hafta çıktısı). **Asgari hedef tamam.** README, PR, karşılıklı inceleme. Rapor Bölüm 4 ve 5'e başlanır. | Furkan: pilot, README. Yağızhan: PR incelemesi. |
| Ça 16.12 | Rapor: Bölüm 4–7, tablolar ve şekiller, referanslar. Yalnızca zaman kalırsa: McNemar ve walk-forward pilotu. | Furkan birleştirir, ikisi yazar |
| Pe 17.12 | Biçim kontrol listesi (8.2), yazım denetimi, PDF, karşılıklı okuma | İkisi |
| Cu 18.12 | Tampon. Yükleme en geç 20:00'de, Classroom'da açıp kontrol. | Bir kişi yükler |

**Bu dönemin asgari hedefi (15.12'ye kadar):**
- Doğru kurulum, iki veri setinde LR ile.
- Tohum döngüsü ve `results.csv`.
- Pilot: doğru + (b5), raporlanan ve gerçek başarım.
- 3.8'deki testlerden bu dönem yazılacak olanlar (3.8'in sonundaki liste).

Walk-forward, McNemar, simülasyon kodu ve diğer hatalı koşullar **yalnızca asgari hedef bittikten sonra** eklenir; yetişmezse bahara kalır ve raporda gelecek zamanla yazılır.

### 5.3 Bahar dönemi (BIL498) hafta hafta plan

Dönem sonu raporundaki Tablo 16 ile aynıdır. Bütün koşulların ön sonuçları güz döneminde alındığı için bahar dönemi sağlamlık analizlerine, yorumlamaya ve final raporuna ayrılır. Haftalar bahar takvimi açıklandığında tarihlendirilir.

| Hafta | İş | Çıktı |
|---|---|---|
| 1 | Dönem sonu raporuna verilen geri bildirimin işlenmesi, planın tarihlendirilmesi | Güncel plan |
| 2 | Sonuçların farklı bir dış test döneminde sınanması ve karar eşiğine duyarlılığının ölçülmesi | Duyarlılık tablosu |
| 3 | (a): bölme tohumu ile model tohumunun etkisinin ayrıştırılması | Tablo |
| 4 | (a): eğitim verisinin E'ye yakınlığının (güncellik) etkisinin ayrıştırılması | Tablo + grafik |
| 5 | (b): ikinci canlı hesap seçeneği (t'de hesaplanabilen son tam merkezli değer) | Grafik |
| 6 | (c): sentetik örnekler çıkarılmış iç testte başarım | Tablo |
| 7 | "Hepsi birlikte": tek tek etkilerle birlikte etkinin karşılaştırılması | Tablo |
| 8 | Kredi kartındaki tekrar eden satırlar çıkarılarak deneylerin yinelenmesi | Ek analiz |
| 9 | Holm düzeltmesi; güven aralıklarının blok uzunluğuna duyarlılığı | Anlamlılık tablosu |
| 10 | Simülasyonda ardışık yükseliş günlerinde pozisyonun korunduğu seçenek | Grafik |
| 11 | Tek sayfalık kontrol listesi (10–12 madde) | PT teslim |
| 12 | Final raporu taslağı | Taslak |
| 13 | Final raporu, depo düzeni | Final raporu |
| 14 | Sunum | Sunum |

---

## 6. Kaynakça: son ve doğrulanmış liste

Bütün künyeler 11.12.2026'da **yayıncı sayfasından** kontrol edildi:

- Cell ve Science bot doğrulaması istediği için [1] ve [2], yayıncının PubMed Central kopyasından okundu.
- [6] için Wiley sayfasındaki içindekiler bölümü kullanıldı.
- Raporda her kaynağa yüklenen iddia da kaynakla karşılaştırıldı.

| # | Künye (şablon biçimi) | Doğrulanan sayfa | Raporda dayanılan iddia | Durum |
|---|---|---|---|---|
| 1 | Kapoor, Sayash, and Arvind Narayanan. "Leakage and the reproducibility crisis in machine-learning-based science." Patterns 4.9 (2023): 100804. | PMC | 17 alan, 294 makale, 8 sızıntı türü | ✔ |
| 2 | Kapoor, Sayash, et al. "REFORMS: Consensus-based recommendations for machine-learning-based science." Science Advances 10.18 (2024): eadk3452. | PMC | 8 modülde 32 maddelik kontrol listesi, sızıntı maddesi | ✔ |
| 3 | Hayat, Khizar, and Baptiste Magnier. "Data leakage and deceptive performance: A critical examination of credit card fraud detection methodologies." Mathematics 13.16 (2025): 2563. | MDPI | SMOTE ve normalizasyonun bölmeden önce uygulanması; sızıntılı modelde %99,9 **duyarlılık** | ✔ (ifade düzeltilecek) |
| 4 | Bustos, Oscar, Alexandra Pomares-Quimbaya, and Rémi Stellian. "Machine learning, stock market forecasting, and market efficiency: a comparative study." International Journal of Data Science and Analytics 20.7 (2025): 6815–6839. | Springer | 55 piyasa ve 65 dönemde ortalama doğruluk **≈ %51**, üçüncü çeyrek < %58; literatürde %90 üzeri bildiren çalışmalar da var | ✔ (ifade düzeltilecek) |
| 5 | Dal Pozzolo, Andrea, et al. "Calibrating probability with undersampling for unbalanced classification." 2015 IEEE Symposium Series on Computational Intelligence. IEEE, 2015: 159–166. | IEEE Xplore + Kaggle | Veri setinin atıf listesindeki çalışmalardan biri | ✔ (ifade düzeltilecek) |
| 6 | López de Prado, Marcos. Advances in financial machine learning. John Wiley & Sons, 2018. | Wiley | Purging ve embargo (7.4); walk-forward yöntemi (12.2) | ✔ |
| 7 | Pedregosa, Fabian, et al. "Scikit-learn: Machine learning in Python." Journal of Machine Learning Research 12 (2011): 2825–2830. | JMLR | Pipeline | ✔ |
| 8 | Lemaître, Guillaume, Fernando Nogueira, and Christos K. Aridas. "Imbalanced-learn: A Python toolbox to tackle the curse of imbalanced datasets in machine learning." Journal of Machine Learning Research 18.17 (2017): 1–5. | JMLR | Örnekleyiciler ve Pipeline | ✔ |
| 9 | Chawla, Nitesh V., et al. "SMOTE: Synthetic minority over-sampling technique." Journal of Artificial Intelligence Research 16 (2002): 321–357. | JAIR | SMOTE | ✔ |
| 10 | Breiman, Leo. "Random forests." Machine Learning 45.1 (2001): 5–32. | Springer | Random Forest | ✔ |
| 11 | Chen, Tianqi, and Carlos Guestrin. "XGBoost: A scalable tree boosting system." Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. 2016: 785–794. | ACM DL | XGBoost | ✔ |
| 12 | Saito, Takaya, and Marc Rehmsmeier. "The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets." PLoS ONE 10.3 (2015): e0118432. | PLOS | Dengesiz veride PR | ✔ |
| 13 | Dietterich, Thomas G. "Approximate statistical tests for comparing supervised classification learning algorithms." Neural Computation 10.7 (1998): 1895–1923. | MIT Press | McNemar testinin tip I hatası düşük | ✔ |
| 14 | Künsch, Hans R. "The jackknife and the bootstrap for general stationary observations." The Annals of Statistics 17.3 (1989): 1217–1241. | Project Euclid | Blok bootstrap (bloklar yerine koyarak örneklenir) | ✔ **yeni** |
| 15 | Machine Learning Group – ULB. "Credit Card Fraud Detection." Kaggle. https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud (Erişim: 17.11.2026) | Kaggle | Veri seti | ✔ **yeni** |
| 16 | Yahoo Finance. "BIST 100 (XU100.IS) Historical Data." https://finance.yahoo.com/quote/XU100.IS/history/ (Erişim: 18.11.2026) | Yahoo Finance (11.12.2026'da açıldı, sayfa başlığı "BIST 100 (XU100.IS) Historical Data") | Veri seti | ✔ **yeni** |

**Metinde düzeltilecek cümleler:**

1. **[4], Bölüm 1, 3 ve 6(iv).** "%50–53" yerine: "55 piyasa ve 65 dönem üzerinde yapılan geniş bir karşılaştırmada ortalama doğruluk yaklaşık %51 bulunmuştur [4]." PT'deki "%80'in üzerinde doğruluk" iddiası için de [4] kullanılabilir. Makale, %90 üzeri bildiren çalışmaları tablosunda listeliyor.
2. **[3], Bölüm 1.** "%99'un üzerinde sonuçlar" yerine: "%99'un üzerinde duyarlılık".
3. **[5], Bölüm 3 ve `docs/literatur_notlari.md`.** "kaynak çalışmasıdır" yerine: "veri setinin atıf yapılan çalışmalarından biridir".
4. **[6], Bölüm 5.** Walk-forward cümlesine [6] eklenir.
5. **[14], [15], [16].** Metinde en az birer kez atıf yapılır: [14] istatistik maddesinde, [15] ve [16] Tablo 1'de (veri setleri). GD kuralı: listedeki her kaynak metinde, metindeki her kaynak listede yer almalı.
6. **Numara sırası.** Mevcut 1–13 korunur ve yeniler sona eklenir. Gelişme raporuyla tutarlılık bozulmaz.

---

## 7. Başarı ölçütleri (GD 13. hafta, Bölüm 6)

1. **Tekrar üretilebilirlik.** `python src/deney.py --hepsi` tek komutla bütün sonuçları üretir. Aynı tohumlarla ikinci çalıştırma aynı `results.csv`'yi verir.
2. **Sızıntısızlık denetimi.** 3.8'deki testlerin hepsi doğru kurulumda geçer ve hatalı kurulumlarda **beklenen yerde** başarısız olur. Bu, testlerin gerçekten hata yakaladığını gösterir.
3. **Kapsam (PT teslim 1).** Her hata × 2 veri seti × 3 model için Δ_R, Δ_E, yanılsama payı ve net yanılsama payı 5 tohumla ortalama ± std olarak; M(·, E) ve Δ_E ayrıca %95 güven aralığıyla raporlanır.
4. **Gerçekçilik kontrolü.** Doğru kurulumun BIST doğruluğu, aynı dönemin çoğunluk sınıfı referansıyla ve literatürdeki ≈%51 düzeyiyle [4] tutarlıdır. **Sızıntı alarmı** mutlak doğruluğa göre değil, **çoğunluk referansının üstündeki farka** göre tanımlanır: doğru kurulum bir dönemde referansı 10 puandan fazla aşarsa incelenir. (Walk-forward 1. blokta LR'nin %65,6 doğruluğu, %67,2 olan referansın altındadır ve alarm değildir.) Her tabloda F1'in yanında "hep yükseliş" referansı ile MCC ya da dengeli doğruluk verilir.
5. **Simülasyon (PT teslim 2).** Doğru kurulum, sızıntılı kurulumlar ve al-tut üç maliyet düzeyinde karşılaştırılır; raporlanan (iç test) ve gerçek (E) getiri yan yana gösterilir.
6. **Kontrol listesi (PT teslim 3).** Tek sayfa olur ve her maddesi projede ölçülen bir hataya ya da [1, 2]'ye dayanır.
7. **Teslim.** Final raporu, depo ve sunum zamanında teslim edilir.

---

## 8. Dönem sonu raporu (3. gönderim)

### 8.1 Bölüm bölüm değişiklikler

| Bölüm | Gelişme raporundan farkı |
|---|---|
| Kapak | Verildiği tarih **18 Aralık 2026** (ya da gerçek teslim günü). Etiketler kalır. TR ve EN başlık ayrı satırlarda. Üyeler duyurudaki biçimle birebir: "21120205711 - Yağızhan Can" (gelişme raporundaki uzun tire "–" yerine kısa tire "-"). |
| 1 | [3] ve [4] cümleleri düzeltilir. Birinci çoğul şahıs kaldırılır. |
| 2 | "amaçlıyoruz" → "amaçlanmaktadır". Amaçlar Δ_E, yanılsama payı ve maliyet duyarlılığıyla güncellenir. |
| 3 | [5] ifadesi düzeltilir. "kuracağız", "kullanacağız", "temel başvurumuzdur" gibi ifadeler edilgen yapıya çevrilir. |
| 4 | Kurulan altyapı (geçmiş zaman, yalnızca gerçekten yapılanlar); D/E bölme şeması (şekil); pilot (altyapı doğrulaması); bütün koşulların ön sonuçları; bahar döneminde tamamlanacaklar; GitHub bağlantısı (zaten var). |
| 5 | 2. ve 3. bölümler: kurulumlar tablosu, (b) pencere aralıkları ve canlı hesap (eğitim–kullanım uyumsuzluğu), (c) için en yakın dolandırıcılığın zamanı, Δ ölçüleri ve net yanılsama payı, McNemar kısıtı ve tohum eşleme kuralı, rastgelelik tablosu, walk-forward [6], maliyet duyarlılığı. "İşlem maliyeti dahil değildir" cümlesi çıkar. |
| 6 | Güz tablosunda 11–13. haftalar **gerçek bitiş tarihleriyle** yazılır (12.12.2026), çünkü gecikmeli yapıldılar. Bahar hafta hafta planı (5.3) ve başarı ölçütleri (7) eklenir. Riskler güncellenir: "500 günlük test" riski artık geçersiz; E'nin 250 gün olması, (a)'daki güncellik karışması ve dolandırıcılıkta az pozitif örnek eklenir. |
| 7 | Güncel görev dağılımı: kim neyi yaptı (11–13. hafta), bahar için kim ne yapacak. |
| Referanslar | Bölüm 6'daki 16 maddelik liste. |

### 8.2 Biçim kontrol listesi (GD; rapor 14.12.2026'da denetlendi, yükleme bekliyor)

- [x] Kapaktaki tarih güncel; yönerge metinleri ve tırnaklar silinmiş, etiketler duruyor.
- [x] **Yedi bölüm adı** ve "Referanslar", `ara_rapor.docx` şablonundakiyle aynı ve 1–7 numaralı. GD: "Bölüm adlarını değiştirmeyiniz." Şablondaki yazım: "Genel Problem Tanımı ve Önemi", "Projenin amaçları", "Benzer çalışmalar", "Projenin genel kapsamı", "Kullanılan/kullanılacak metod ve araçlar", "Belirlenen iş zaman çizelgesi ve başarı faktörleri", "Proje yönetim şekli". (14.12.2026: bu maddede önceden farklı bir yazım vardı; duyurunun aslı ve şablon karşılaştırılarak düzeltildi.)
- [x] Doğrudan alıntılar tırnak içinde ve kaynaklı (GD çalışma kuralı).
- [x] Geçmiş işler geçmiş zamanla, gelecek işler gelecek zamanla yazılmış. Tamamlanan iş "yapılacaktır" diye yazılmamış.
- [x] **Her tabloda** "Tablo N." başlığı tablonun üstünde. Gelişme raporundaki tabloların hiçbirinde yoktu.
- [x] Her şeklin başlığı altında. Metinde her tabloya ve şekle numarasıyla atıf var.
- [x] Tablolar metin olarak girilmiş, ekran görüntüsü değil. Grafikler gerçekten rapora eklenmiş.
- [x] Bölüm 4'teki veri incelemesi tablo ve şekillerle gösterilmiş (Tablo 1–3, Şekil 1–4).
- [x] Referanslar şablon örneğindeki gibi numaralı liste ("1. Cormen, Thomas H., et al. Introduction to algorithms. MIT press, 2009."). Bütün raporda tek bir kaynak gösterme biçimi kullanılmış; çoklu atıf hep "[7, 8]" biçiminde.
- [x] Atıflar "... etkiler [2]." biçiminde (noktadan önce, bir boşlukla).
- [x] Listedeki her kaynak metinde, metindeki her kaynak listede var. Web kaynaklarında bağlantı ve erişim tarihi var.
- [x] Birinci şahıs ve konuşma dili yok ("-yoruz", "-acağız", "bizim").
- [x] Yazım denetimi yapılmış; düzenleme notu ya da şablon ifadesi kalmamış.
- [x] Raporda tek yazı tipi ve tek tür madde işareti var. Kapak dışındaki sayfalar numaralı.
- [x] Dosya `BIL497_Gonderim3_Can_Topcu.pdf`. Başında ya da sonunda fazladan karakter yok.
- [ ] Rapor PDF olarak, grup adına tek dosya olarak, Classroom'a tek kez yüklendi. Boş ya da ilgisiz dosya yüklenmedi. Yüklendikten sonra Classroom'da açılıp kontrol edildi.

### 8.3 Tablo ve şekil numaraları

| No | İçerik | Bölüm |
|---|---|---|
| Tablo 1 | Kullanılan veri setleri | 4 |
| Tablo 2 | BIST 100 ilk inceleme ve keşif analizi | 4 |
| Tablo 3 | Kredi kartı veri seti ilk inceleme ve keşif analizi | 4 |
| Tablo 4 | Bölme düzeni: dönemlerin boyutları | 4 |
| Tablo 5 | Pilot sonuçları: BIST 100, Lojistik Regresyon (5 tohum; bütün hücrelerde standart sapma 0) | 4 |
| Tablo 6 | Doğru kurulumda walk-forward sonuçları (BIST 100, Lojistik Regresyon) | 4 |
| Tablo 7 | Pilotta toplam getirinin işlem maliyetine duyarlılığı | 4 |
| Tablo 8 | BIST 100 ön sonuçları: doğruluk (%), 5 tohumun ortalaması ± standart sapma (rap.: raporlanan) | 4 |
| Tablo 9 | Kredi kartı ön sonuçları: F1, 5 tohumun ortalaması ± standart sapma (rap.: raporlanan) | 4 |
| Tablo 10 | Danışman geri bildirimi ve yapılan değişiklikler | 4 |
| Tablo 11 | Kurulumlar ve her birinde değişen tasarım kararı | 5 |
| Tablo 12 | (b) hatasında pencerelerin kapsadığı günler (t: tahmin günü) | 5 |
| Tablo 13 | Koşullara göre tohumla değişen rastgelelik kaynakları | 5 |
| Tablo 14 | Model ve ön işleme ayarları | 5 |
| Tablo 15 | Güz dönemi iş paketleri ve durumları | 6 |
| Tablo 16 | Bahar dönemi hafta hafta iş planı | 6 |
| Tablo 17 | Başarı ölçütleri | 6 |
| Tablo 18 | Üyelerin katkıları ve görev dağılımı | 7 |
| Şekil 1 | XU100 kapanış serisi; kırmızı çizgi 27.07.2020 tarihini gösterir | 4 |
| Şekil 2 | Ertesi gün yön dağılımı (2.499 gün) | 4 |
| Şekil 3 | Kredi kartı veri setinde sınıf dağılımı (log ölçek) | 4 |
| Şekil 4 | Dolandırıcılık işlemlerinin zamana dağılımı; kırmızı çizgi dış test döneminin başlangıcıdır | 4 |
| Şekil 5 | Geliştirme (iç eğitim ve iç test) ve dış test dönemleri (`results/sekiller/sekil5_bolme.png`) | 4 |
| Şekil 6 | Pilotta raporlanan ve gerçek doğruluk (`results/pilot/pilot_raporlanan_gercek.png`) | 4 |
| Şekil 7 | Pilotta maliyet düzeyine göre raporlanan ve gerçek toplam getiri (dikey ölçekler farklıdır) (`results/pilot/pilot_maliyet.png`) | 4 |
| Şekil 8 | Bütün koşullarda raporlanan ve gerçek başarım (ön sonuç) (`results/sekiller/sekil6_raporlanan_gercek.png`) | 4 |

Depodaki `results/sekiller/` şekilleri rapordakilerden bağımsız adlandırılmıştır; raporda kullanılanlar yukarıda belirtilmiştir.

Her tablo ve şekle metinde numarasıyla atıf yapılır ("Tablo 4'te görüldüğü gibi").

---

## 9. Görev dağılımı ve katkılar

Güz sonu işinin gerçek dağılımı (commit geçmişiyle uyumlu). İlk plandaki veri seti bazlı paylaşım uygulanmadı: deney kodu 11–12.12.2026'da tek dalda yazıldı.

| | Yağızhan Can | Furkan Topçu |
|---|---|---|
| 11–14. hafta | Kodun ve sonuçların gözden geçirilmesi, deneylerin ikinci bilgisayarda yeniden çalıştırılması, pilotun bağımsız hesapla doğrulanması; XGBoost'un iş parçacığı sorunu; `pilot.py`; denetim düzeltmeleri; dalın birleştirilmesi; dönem sonu raporu | Yol haritası; deney altyapısı (`src/`), sızıntı testleri, `ozet.py`; deneylerin çalıştırılması; kaynak künyelerinin doğrulanması; bağımsız denetim listesi |
| Bahar | Kredi kartı: (a), (c), (d), tekrar eden satırlar; güven aralıkları, McNemar, Holm; farklı dış test dönemi ve karar eşiği duyarlılığı | BIST: (a), (b), (d), tohum ayrıştırması; simülasyon ve grafikler; kontrol listesi, final raporunun birleştirilmesi |

---

## 10. Kararlar (uygulandı)

| # | Karar | Öneri |
|---|---|---|
| K1 | Dolandırıcılıkta E'nin büyüklüğü | Son %20 (75 dolandırıcılık) |
| K2 | XGBoost'ta tohumun etkili olması (RF'de zaten etkili) | `subsample` ve `colsample_bytree` 0,8 |
| K3 | Maliyetin uygulanışı | Alım ve satımda ayrı ayrı c (işlem yapılan gün başına 2c); "çift başına c" yorumu ek satırda; al-tut stratejisine de giriş ve çıkışta c |
| K4 | (b)'nin E'deki değerlendirmesi | Canlı ortamda hesaplanabilen (t'de kesilmiş) merkezlenmiş ortalama, eğitim–kullanım uyumsuzluğu olarak adlandırılır. D içindeki (b) öznitelikleri D'nin sonunda kesilmiş seriden hesaplanır. |
| K5 | (c)'de sentetik örneklerin zamanı ve dolandırıcılıkta sıra | Bütün kurulumlarda sıra **Scaler → SMOTE → model**; ölçekleyici her zaman gerçek satırlara uydurulur. (c)'de SMOTE doğru kurulumla aynı (ölçeklenmiş, Time'sız) uzayda ve aynı ayarla çalışır; sentetik örneğe en yakın gerçek dolandırıcılığın Time değeri atanır. |
| K6 | Pilot ve kapsam | Pilot: BIST, LR, doğru kurulum + (b) hatası (b5, b10, b20); iç test ve E; McNemar, walk-forward ve maliyet duyarlılığıyla. Bütün koşullar raporda "ön sonuç" olarak kısa tablolarla verilir. |
| K7 | Gerçek başarımın ölçülmesi | İç eğitimle uydurulmuş model yeniden eğitilmeden E'ye uygulanır |
| K8 | Çoklu tohumda McNemar | Tohumlar eşlenir; medyan p ve 5 tohumun kaçında anlamlı olduğu raporlanır; kesin (binom) McNemar |
| K9 | Kredi kartında Amount | `log(1 + Amount)`; bütün kurulumlarda aynı, sızıntısız (3.2, 3.9) |
| K10 | Bölme sınırları | Tarihe bağlı; hatalı kurulumlar yalnızca satır düşürebilir, oranı yeniden hesaplamaz (3.1) |

---

## 11. Bağımsız inceleme kaydı (11.12.2026)

Belge, ayrı bir uzman ajana (ML metodolojisi ve finansal ML hakemi rolünde) üç kaynak belge, gelişme raporu ve depo koduyla birlikte eleştirel olarak inceletildi. Benimsenen düzeltmeler:

- Kritik:
  - Gerçek başarımın yeniden eğitim olmadan ölçülmesi (K7).
  - (c)'de SMOTE'un Time'sız ve aynı uzayda uygulanması (K5).
  - (b)'de D sınırında E fiyatlarının özniteliğe sızmasının önlenmesi.
- Önemli:
  - Çift pencerelerin gelecek gün aralıkları.
  - Canlı hesabın eğitim–kullanım uyumsuzluğu olarak adlandırılması.
  - Net yanılsama payı.
  - Tohum eşlemeli McNemar (K8).
  - (a)'daki güncellik karışmasının sınırlılık olarak yazılması.
  - Çoğunluk referansının yeniden hesaplanması.
  - Kapsamın asgari hedefe daraltılması ve rapora 15.12'de başlanması.
  - Maliyet tanımı ve al-tut stratejisine de maliyet uygulanması.
  - İç test ve bloklardaki dolandırıcılık sayımı.
- Küçük:
  - Şekil sırası.
  - Bölüm adlarının tamamının kontrolü.
  - Gecikmeli haftalarda gerçek tarih yazılması.
  - Blok uzunluğu.
  - `subsample` gerekçesi.
  - README ve artık dosya.
  - Sınırı aşan tekrar eden satırların sayılması.

İncelemenin değiştirilmemesini önerdiği noktalar:
- Ortak E.
- 1 günlük purge.
- McNemar kısıtı.
- (d) yorumu.
- Danışmanın terimlerinin aynen kullanılması.
- Maliyetsiz ana sonuç ile duyarlılık analizinin birlikte verilmesi.

Bu noktalar aynen korundu.

### İkinci bağımsız inceleme (11.12.2026)

Kütüphane davranışları sabit sürümlerle doğrulandıktan (3.9) sonra belge ikinci bir hakem ajana inceletildi. Benimsenen düzeltmeler:

- Kritik: dolandırıcılıkta (d)'de iki kararın birden değişmesi. SMOTE → Scaler sırası, (d)'de ölçekleyicinin SMOTE'suz veriye uydurulmasını da değiştiriyordu. Sıra bütün kurulumlarda Scaler → SMOTE oldu (K5).
- Önemli:
  - Bölme sınırlarının tarihe bağlanması (K10).
  - McNemar'da b + c = 0 durumu.
  - Güven aralığının yalnızca E'de tanımlı ölçüler için ve eşleştirilmiş bootstrap ile verilmesi.
  - Simülasyonun raporlanan (iç test) ve gerçek (E) olarak yan yana verilmesi.
  - Pilot gerekçesinin düzeltilmesi.
  - Asgari hedefteki testlerin bu dönem yazılacaklarla sınırlanması.
  - Takvimin bir gün kaydırılması; kod gerektirmeyen rapor düzeltmelerinin 13.12'de başlaması.
- Küçük: canlı hesap ve LR determinizmi testleri (9, 10), rastgelelik tablosuna (d)-dolandırıcılık ve "Hepsi" satırları, Tablo 5 notu, CSV şeması, bölüm adlarının tam listesi, tırnak kuralı, K2 ifadesi, medyan p'nin betimleyici olduğu.

Benimsenmeyen: bahar haftalarına tarih yazılması. Bahar takvimi henüz açıklanmadığı için tarih uydurulmaz; haftalar takvim gelince tarihlendirilir.
