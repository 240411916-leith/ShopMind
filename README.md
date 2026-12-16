# ShopMind

ShopMind, sekiz ürünlük bir mağazada kullanıcı davranışlarına göre üç ürün öneren bir Flask uygulamasıdır. PostgreSQL hem davranış kayıtlarını hem de model çıktılarını saklar. Kullanıcılar hesap açabilir, ürün arayabilir, favorilerini ve sepetlerini yönetebilir.

**Biruni Üniversitesi · Yazılım Mühendisliği · Veritabanı Yönetim Sistemleri**  
Leith Sallora

## Windows üzerinde yerel kurulum

Test ortamında Python 3.13.2 ve PostgreSQL 19 kullanıldı. PowerShell komutlarını proje klasöründe çalıştırın. PostgreSQL farklı bir dizindeyse aşağıdaki `$pg` değişkenini güncelleyin.

### 1. Python ortamını hazırlayın

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Boş veritabanını hazırlayın

Bu adım yalnızca **yeni kurulum** içindir. Mevcut bir ShopMind veritabanında oluşturma ve içe aktarma komutlarını tekrarlamayın. PostgreSQL hizmetinin çalıştığını doğrulayın. Varsayılan bağlantı ayarları `database.py` içinde localhost, 5433, postgres ve shopmind olarak tanımlıdır. Kendi ortamınızda farklıysa hem dosyayı hem komutları uyarlayın. Parola çalıştırma sırasında terminalden istenir.

```powershell
$pg = "C:\Program Files\PostgreSQL\19\bin"
& "$pg\createdb.exe" -h localhost -p 5433 -U postgres shopmind
& "$pg\psql.exe" -h localhost -p 5433 -U postgres -d shopmind -v ON_ERROR_STOP=1 -f database_schema.sql
& "$pg\psql.exe" -h localhost -p 5433 -U postgres -d shopmind -v ON_ERROR_STOP=1 -f database_seed.sql
```

Her komuttan sonra hata varsa devam etmeden önce çözün. Şema dosyası tablo ve ilişkileri, başlangıç verisi ise kategori ve ürünleri içerir. Aşağıdaki sorguda sekiz ürün beklenir.

```powershell
& "$pg\psql.exe" -h localhost -p 5433 -U postgres -d shopmind -c "SELECT COUNT(*) FROM products;"
```

### 3. Eğitim verisini oluşturun ve uygulamayı başlatın

İlk komutu yalnızca `training_interactions` tablosu boşken çalıştırın. İkinci komut modeli değerlendirir ve sonucu `model_evaluations` tablosuna ekler.

```powershell
.\venv\Scripts\python.exe generate_data.py
.\venv\Scripts\python.exe evaluate_model.py
.\venv\Scripts\python.exe -m flask --app app run --port=5052
```

[Mağazayı açın](http://127.0.0.1:5052/), yeni bir hesap oluşturun ve giriş yapın. Bir ürünü görüntüleyip sepete ekleyin. Aynı tarayıcıda [öneri yanıtını](http://127.0.0.1:5052/api/recommendations) inceleyin. Sunucuyu durdurmak için Ctrl+C kullanın. Bu yapılandırma yerel geliştirme içindir.

## Öneriler nasıl hesaplanır?

1. Görüntüleme 1, favoriye ekleme 3, sepete ekleme 5 puan getirir. Aynı kullanıcı ve ürün için puanlar toplanır.
2. Eğitim verileri PostgreSQL’den okunur. pandas ile kullanıcı-ürün matrisi hazırlanır. Eksik etkileşimler sıfır kabul edilir.
3. Model, kosinüs benzerliğiyle en yakın beş sanal kullanıcıyı bulur. Komşuların ürün puanlarını benzerlikle ağırlıklandırır.
4. Önce görülmemiş ürünler seçilir. Üç öneri tamamlanamazsa daha önce görülen ürünler de değerlendirilir. Geçmişi olmayan kullanıcıya ortalama eğitim puanı en yüksek ürünler sunulur.
5. Arayüz, güncelleme için `POST /api/recommendations/update` isteğini gönderir. Sonuçlar `recommendations` tablosuna yazılır ve `GET /api/recommendations` üzerinden gösterilir.

## Deney sonuçları

Deneyde 500 sanal kullanıcıdan 3.952 etkileşim üretildi. Eğitim ve test kullanıcıları 400/100 olarak ayrıldı. Her test kullanıcısının son ürünü gizlendi. Bu ürünün ilk etkileşiminden önceki geçmiş kullanılarak kalan beş adaydan üçü önerildi.

| Ölçüt | Sonuç |
|---|---:|
| KNN Hit Rate@3 | %74,00 |
| Popülerlik Hit Rate@3 | %62,00 |
| Precision@3 | %24,67 |
| Recall@3 | %74,00 |
| F1@3 | %37,00 |

KNN, bu testte popülerlik yönteminden 12 yüzde puan daha yüksek isabet sağladı. Her kullanıcı için tek hedef bulunduğundan Precision@3 en fazla %33,33 olabilir. Bu ölçümler sentetik veriye ve küçük bir kataloğa aittir.

## Diyagramlar

![Sistem mimarisi](diagrams/ShopMind_Architecture.png)

![Varlık-ilişki diyagramı](diagrams/ShopMind_ER.png)
