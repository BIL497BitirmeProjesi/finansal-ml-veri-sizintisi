# Literatür notları

1–13 numaraları öneri formundaki ve gelişme raporundaki "Referanslar" listesiyle aynıdır; 14–16 dönem sonu raporunda eklendi. Bütün künyeler 11.12.2026'da yayıncı sayfasından doğrulandı (bkz. `docs/yol_haritasi.md`, Bölüm 6).

| # | Kaynak | Kısa not | Projede kullanıldığı yer |
|---|---|---|---|
| 1 | Kapoor & Narayanan (2023), *Patterns* | 17 alanda 294 makaleyi etkileyen sızıntıları 8 türlük bir taksonomide topluyor. | Hataların sınıflandırılması, kontrol listesi |
| 2 | Kapoor ve ark. (2024), REFORMS, *Science Advances* | ML tabanlı bilim için 32 maddelik kontrol listesi; veri sızıntısı ayrı modül. | Kontrol listesi, tekrar üretilebilirlik |
| 3 | Hayat & Magnier (2025), *Mathematics* | ULB verisinde SMOTE/normalizasyonu bölmeden önce yapan çalışmaları inceliyor; sızıntılı basit ağ %99,9 duyarlılığa ulaşıyor. | Hata (c), (d) |
| 4 | Bustos, Pomares-Quimbaya & Stellian (2025), *IJDSA* | 55 piyasa ve 65 dönemde yön tahmini; ortalama doğruluk yaklaşık %51, üçüncü çeyrek %58'in altında. Literatürde %90 üzeri bildiren çalışmaları da listeliyor. | Doğru kurulum için beklenen başarı |
| 5 | Dal Pozzolo ve ark. (2015), IEEE SSCI | ULB kredi kartı dolandırıcılığı veri setinin atıf yapılan çalışmalarından biri (Kaggle sayfasındaki atıf listesinde). | Veri seti |
| 6 | López de Prado (2018), *Advances in Financial ML* | Finansal veride purging/embargo (Bölüm 7.4) ve walk-forward (Bölüm 12.2). | 1 günlük purge, walk-forward |
| 7 | Pedregosa ve ark. (2011), *JMLR* | scikit-learn; Pipeline ile ön işlemenin yalnızca eğitimde öğrenilmesi. | Doğru kurulum |
| 8 | Lemaître ve ark. (2017), *JMLR* | imbalanced-learn; örnekleyiciler yalnızca `fit` sırasında uygulanır. | SMOTE Pipeline |
| 9 | Chawla ve ark. (2002), *JAIR* | SMOTE yöntemi. | Hata (c) |
| 10 | Breiman (2001), *Machine Learning* | Random Forest. | Model |
| 11 | Chen & Guestrin (2016), KDD | XGBoost. | Model |
| 12 | Saito & Rehmsmeier (2015), *PLoS ONE* | Dengesiz veride PR eğrisi ROC'tan daha bilgilendirici. | PR-AUC metriği |
| 13 | Dietterich (1998), *Neural Computation* | Sınıflandırıcı karşılaştırmada McNemar testi önerisi. | İstatistiksel test |
| 14 | Künsch (1989), *The Annals of Statistics* | Durağan gözlemler için blok bootstrap: ardışık bloklar yerine koyarak örneklenir. | Dış test güven aralıkları (BIST) |
| 15 | Machine Learning Group – ULB, Kaggle (erişim 17.11.2026) | Kredi Kartı Dolandırıcılığı veri seti. | Veri seti |
| 16 | Yahoo Finance, XU100.IS geçmiş verileri (erişim 18.11.2026) | BIST 100 günlük kapanış verisi. | Veri seti |
