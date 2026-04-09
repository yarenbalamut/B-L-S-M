<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/SimPy-4.1.1-green?logo=python&logoColor=white" alt="SimPy"/>
  <img src="https://img.shields.io/badge/Flask-3.1.0-red?logo=flask&logoColor=white" alt="Flask"/>
</p>

---

<div align="center">

# ⚡ Elektrikli Araç Şarj İstasyonu Simülasyonu

### Benzetim Programlama Dersi – Proje Raporu

**Yaren Balamut**

*Benzetim Programlama*

*Nisan 2026*

---

</div>

---

## 📋 İçindekiler

1. [Proje Hakkında](#-proje-hakkında)
2. [Amaç ve Hedefler](#-amaç-ve-hedefler)
3. [Kullanılan Teknolojiler](#-kullanılan-teknolojiler)
4. [Sistem Mimarisi](#-sistem-mimarisi)
5. [Simülasyon Parametreleri](#-simülasyon-parametreleri)
6. [Öncelik Sistemi](#-öncelik-sistemi)
7. [Kurulum ve Çalıştırma](#-kurulum-ve-çalıştırma)
8. [Dashboard Görünümü](#-dashboard-görünümü)
9. [Simülasyon Sonuçları ve Grafikler](#-simülasyon-sonuçları-ve-grafikler)
10. [Optimal Ünite Analizi](#-optimal-ünite-analizi)
11. [Sonuç ve Değerlendirme](#-sonuç-ve-değerlendirme)

---

## 🔍 Proje Hakkında

Bu proje, **SimPy** kesikli olay simülasyon kütüphanesi ve **Flask** web çatısı kullanılarak geliştirilmiş bir **Elektrikli Araç DC Hızlı Şarj İstasyonu Simülasyonu**'dur. Simülasyon, gerçek dünya şarj istasyonu dinamiklerini modelleyerek, sürücü bekleme sürelerini **15 dakikanın altında** tutmak için gereken **optimal şarj ünitesi sayısını** belirlemeyi amaçlar.

Proje, canlı bir web dashboard üzerinden gerçek zamanlı olarak izlenebilen, etkileşimli ve parametre ayarlanabilir bir simülasyon ortamı sunar.

---

## 🎯 Amaç ve Hedefler

| Hedef | Açıklama |
|-------|----------|
| **Ana Hedef** | Sürücü bekleme sürelerini ≤ 15 dk tutacak minimum DC şarj ünitesi sayısını bulmak |
| **Maksimum Bekleme** | Hiçbir aracın 30 dk'dan fazla beklememesi |
| **Kapasite Analizi** | Farklı ünite sayılarıyla (1-10) karşılaştırmalı analiz |
| **Öncelik Yönetimi** | Batarya seviyesi düşük araçlara öncelikli şarj hizmeti |
| **Gerçek Zamanlı İzleme** | Web tabanlı canlı dashboard ile simülasyon takibi |

---

## 🛠 Kullanılan Teknolojiler

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **Python** | 3.13 | Ana programlama dili |
| **SimPy** | 4.1.1 | Kesikli olay simülasyonu (PriorityResource) |
| **Flask** | 3.1.0 | Web sunucusu ve API endpoints |
| **Chart.js** | 4.4.4 | Gerçek zamanlı grafik görselleştirme |
| **SSE** | — | Server-Sent Events ile canlı veri akışı |
| **HTML/CSS/JS** | — | Dashboard arayüzü (dark theme) |

---

## 🏗 Sistem Mimarisi

```
┌─────────────────────────────────────────────────────────┐
│                    KULLANICI (Tarayıcı)                  │
│  ┌───────────────────────────────────────────────────┐  │
│  │           Canlı Dashboard (index.html)            │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │  │
│  │  │ KPI Kart.│ │ Grafikler│ │ Şarj Ünite Görsel│  │  │
│  │  └──────────┘ └──────────┘ └──────────────────┘  │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │  │
│  │  │ Kontrol  │ │ Kuyruk   │ │ Olay Günlüğü     │  │  │
│  │  └──────────┘ └──────────┘ └──────────────────┘  │  │
│  └───────────────────────────────────────────────────┘  │
│                    ↕ SSE / REST API                      │
├─────────────────────────────────────────────────────────┤
│                  Flask Sunucusu (app.py)                 │
│  /api/start  /api/stop  /api/pause  /api/stream         │
│  /api/speed  /api/optimize                              │
├─────────────────────────────────────────────────────────┤
│              SimPy Motor (simulation.py)                 │
│  ┌────────────────────────────────────────────────┐     │
│  │  ChargingStation Sınıfı                        │     │
│  │  ├─ PriorityResource (DC Şarj Üniteleri)      │     │
│  │  ├─ Araç Üreteci (Poisson süreci)             │     │
│  │  ├─ Şarj Süreci (değişken süreler)            │     │
│  │  └─ İstatistik Toplayıcı                      │     │
│  └────────────────────────────────────────────────┘     │
│  ┌────────────────────────────────────────────────┐     │
│  │  run_optimization() – Toplu Analiz Fonksiyonu  │     │
│  └────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────┘
```

---

## ⚙ Simülasyon Parametreleri

| Parametre | Varsayılan | Aralık | Açıklama |
|-----------|-----------|--------|----------|
| DC Şarj Ünitesi | 3 | 1 – 10 | İstasyondaki eş zamanlı şarj kapasitesi |
| Araç Geliş Aralığı | 5 dk | 1 – 15 dk | Poisson dağılımlı ortalama geliş süresi |
| Şarj Gücü | 100 kW | 50 – 350 kW | DC hızlı şarj çıkış gücü |
| Simülasyon Süresi | 8 saat | 1 – 24 saat | Toplam simülasyon zaman penceresi |
| Hız Çarpanı | 5x | 1x – 50x | Gerçek zamanlı görselleştirme hızı |
| Şarj Verimi | %90 | Sabit | Enerji dönüşüm verimliliği |
| Hedef Batarya | %80 | Sabit | Her aracın şarj hedefi |

### Araç Tipleri ve Batarya Kapasiteleri

| Araç Tipi | Min Kapasite (kWh) | Max Kapasite (kWh) |
|-----------|-------------------|-------------------|
| 🚗 Sedan | 40 | 60 |
| 🚙 SUV | 60 | 85 |
| 🚐 Ticari | 80 | 100 |

---

## 🏷 Öncelik Sistemi

Simülasyon, **PriorityResource** kullanarak batarya seviyesine göre 4 kademeli önceliklendirme uygular:

| Öncelik | Seviye | Batarya Aralığı | Açıklama |
|---------|--------|-----------------|----------|
| 🔴 **P1** | Acil | < %10 | Bataryası kritik seviyede, en öncelikli |
| 🟡 **P2** | Yüksek | %10 – %20 | Düşük batarya, yüksek öncelik |
| 🔵 **P3** | Normal | %20 – %30 | Standart şarj ihtiyacı |
| ⚪ **P4** | Düşük | > %30 | Yeterli batarya, en düşük öncelik |

> P1 öncelikli bir araç geldiğinde, kuyrukta bekleyen P4 araçların önüne geçer.

---

## 🚀 Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10+
- pip paket yöneticisi

### Terminal Komutları

```bash
# 1. Proje dizinine git
cd Elektrikli_Arac_Sarj_Simulasyonu

# 2. Sanal ortam oluştur
python -m venv venv

# 3. Sanal ortamı aktifleştir (Windows)
venv\Scripts\activate

# 4. Bağımlılıkları kur
pip install -r requirements.txt

# 5. Uygulamayı başlat (Aktif venv ile)
python app.py

# VEYA (Launcher hatası alırsanız doğrudan venv yoluyla)
.\venv\Scripts\python.exe app.py
```

> ⚠️ **Not:** Bağımlılıklar sanal ortam içine kurulmalıdır. Sanal ortam aktif değilse `ModuleNotFoundError: No module named 'flask'` hatası alırsınız.

Tarayıcıda **http://127.0.0.1:5000** adresine giderek dashboard'u kullanabilirsiniz.

### Bağımlılıklar

| Paket | Versiyon |
|-------|----------|
| SimPy | 4.1.1 |
| Flask | 3.1.0 |

---

## 📊 Dashboard Görünümü

### Genel Dashboard – Simülasyon Çalışırken

Aşağıdaki görüntü, simülasyonun aktif olarak çalıştığı anı göstermektedir. Üst kısımda ilerleme çubuğu, KPI kartları, şarj üniteleri, bekleme kuyruğu ve sol panelde kontrol ayarları görünmektedir.

![Dashboard Genel Görünüm – Simülasyon Aktif](screenshots/08_simulasyon_calisirken.png)

**Dashboard Bileşenleri:**
- **İlerleme Çubuğu:** Simülasyonun yüzde kaçının tamamlandığını gösterir
- **KPI Kartları:** Şarj edilen araç sayısı, ortalama bekleme, doluluk oranı, 15dk üzeri bekleyen
- **Şarj Ünite Görselleri:** Her ünitenin anlık durumu ve şarj yüzdesi
- **Bekleme Kuyruğu:** Sıradaki araçlar ve öncelik seviyeleri
- **Kontrol Paneli:** Parametre ayarları ve simülasyon kontrol butonları

---

### KPI Kartları ve Şarj Üniteleri

Simülasyonun tamamlanmasının ardından elde edilen temel performans göstergeleri ve şarj ünitelerinin son durumu:

![KPI Kartları ve Şarj Üniteleri](screenshots/02_kpi_sarj_uniteleri.png)

**KPI Metrikleri:**
- **Şarj Edilen:** Simülasyon süresince toplam şarj edilen araç sayısı
- **Ort. Bekleme (dk):** Tüm araçların ortalama bekleme süresi
- **Doluluk Oranı:** Şarj ünitelerinin ne kadar süre meşgul kaldığı (%)
- **>15dk Bekleyen:** Hedefin üzerinde bekleyen araç sayısı

---

## 📈 Simülasyon Sonuçları ve Grafikler

### Bekleme Kuyruğu ve Öncelik Dağılımı

3 ünitelik bir konfigürasyonda, yoğun saatlerde kuyruk uzunluğunun nasıl arttığı görülmektedir. Renkler, araçların öncelik seviyelerini temsil eder:

![Bekleme Kuyruğu](screenshots/03_bekleme_kuyrugu.png)

- 🔴 Kırmızı kenarlıklı araçlar: P1 (Acil) ve P2 (Yüksek) öncelikli
- 🔵 Mavi/Cyan kenarlıklı araçlar: P3 (Normal) öncelikli
- ⚪ Gri kenarlıklı araçlar: P4 (Düşük) öncelikli

---

### Bekleme Süresi Trendi ve Doluluk & Kuyruk Grafikleri

Sol grafik **bekleme süresi trendini**, sağ grafik ise **doluluk oranı ve kuyruk uzunluğunu** zaman ekseninde göstermektedir:

![Grafikler – Bekleme Trendi ve Doluluk](screenshots/04_grafikler_trend.png)

**Sol Grafik – Bekleme Süresi Trendi:**
- 🟢 Yeşil çizgi: Ortalama bekleme süresi (dk)
- 🔴 Kırmızı kesikli çizgi: Maksimum bekleme süresi (dk)
- 🟡 Sarı kesikli çizgi: 15 dk hedef sınırı

**Sağ Grafik – Doluluk & Kuyruk:**
- 🔵 Mavi çizgi: Doluluk oranı (%)
- 🟣 Mor çizgi: Kuyrukta bekleyen araç sayısı

> **Yorum:** 3 ünite ile simülasyonun ilerleyen dakikalarında bekleme süreleri ve kuyruk uzunluğu hızla artmaktadır. Bu durum, 3 ünitenin bu trafik yoğunluğu için **yetersiz** olduğunu göstermektedir.

---

### Olay Günlüğü ve Öncelik Sistemi

Sol panel, canlı olay günlüğünü ve öncelik sistemi açıklamasını içerir:

![Olay Günlüğü ve Öncelik Sistemi](screenshots/05_olay_gunlugu_oncelik.png)

**Olay Türleri:**
- 🟡 Sarı: Araç geldi (tip, batarya seviyesi, öncelik bilgisi)
- 🟢 Yeşil: Şarj başladı (bekleme süresi, tahmini şarj süresi)
- 🔵 Mavi: Şarj tamamlandı

---

### Dashboard Tamamlanmış Görünüm

Simülasyon tamamlandığında dashboard'un son durumu:

![Dashboard Tamamlanmış Durum](screenshots/01_dashboard_genel.png)

---

## 🔬 Optimal Ünite Analizi

Optimal ünite analizi, **1'den 10'a kadar** farklı DC şarj ünitesi sayısıyla simülasyonu **3'er kez** çalıştırarak, 15 dakikalık bekleme hedefini karşılayan minimum ünite sayısını otomatik olarak belirler.

### Analiz Sonucu

![Optimal Ünite Analizi – Sonuç ve Grafik](screenshots/06_optimal_analiz.png)

**Bulgu:** Optimal DC şarj ünitesi sayısı **8** olarak belirlenmiştir. 8 ünite ile ortalama bekleme süresi 15 dakikanın altında kalmaktadır.

### Detaylı Karşılaştırma Tablosu

![Optimal Ünite Analizi – Karşılaştırma Tablosu](screenshots/07_optimal_tablo.png)

| Ünite Sayısı | Ort. Bekleme | Max Bekleme | >15dk Araç | Hedef Karşılandı mı? |
|:---:|:---:|:---:|:---:|:---:|
| 1 | ~61 dk | ~317 dk | ~11 | ❌ |
| 2 | ~64 dk | ~280 dk | ~16 | ❌ |
| 3 | ~40 dk | ~244 dk | ~25 | ❌ |
| 4 | ~29 dk | ~180 dk | ~21 | ❌ |
| 5 | ~20 dk | ~100 dk | ~14 | ❌ |
| 6 | ~8 dk | ~60 dk | ~5 | ❌ |
| 7 | ~3 dk | ~35 dk | ~1 | ❌ |
| **8** | **~1 dk** | **~15 dk** | **0** | **✅** |
| 9 | ~0 dk | ~8 dk | 0 | ✅ |
| 10 | ~0 dk | ~3 dk | 0 | ✅ |

> **Sonuç:** Ünite sayısı arttıkça bekleme süreleri üssel olarak düşmektedir. **8 ünite**, hedefleri karşılayan en ekonomik çözümdür.

---

## 📝 Sonuç ve Değerlendirme

### Temel Bulgular

1. **3 ünite yetersizdir:** Varsayılan 3 DC ünite konfigürasyonu ile ortalama bekleme süresi 40 dakikanın üzerine çıkmakta, kuyruk sürekli büyümektedir.

2. **Optimal sayı 8 ünitedir:** 8 DC hızlı şarj ünitesi ile:
   - Ortalama bekleme süresi ≈ 1 dk (hedef: ≤ 15 dk ✅)
   - Maksimum bekleme süresi ≈ 15 dk (hedef: ≤ 30 dk ✅)
   - 15 dakikayı aşan araç sayısı: 0

3. **Öncelik sistemi etkilidir:** PriorityResource kullanımı sayesinde, bataryası kritik seviyede (%10 altı) olan araçlar kuyrukta önne alınarak acil durumlar yönetilebilmektedir.

4. **Poisson dağılımı gerçekçidir:** Araç geliş aralıklarının üstel dağılım (`expovariate`) ile modellenmesi, gerçek dünyadaki rastgele geliş paternlerini başarıyla yansıtmaktadır.

### SimPy'nin Rolü

- **PriorityResource:** Öncelikli kuyruk yönetimi için kullanıldı
- **Environment:** Kesikli olay simülasyonu motoru olarak görev yaptı
- **Process:** Araç geliş ve şarj süreçleri bağımsız süreçler olarak modellendi
- **Timeout:** Şarj süreleri, enerji hesabına dayalı olarak dinamik belirlendi

### Projenin Katkıları

- Gerçek zamanlı web tabanlı dashboard ile simülasyon sonuçlarının canlı izlenmesi
- Parametre ayarlama ile farklı senaryoların hızlıca test edilebilmesi
- Otomatik optimizasyon analizi ile veri odaklı karar desteği
- Dark theme modern arayüz tasarımı ile kullanıcı deneyimi

---

<div align="center">

**Yaren Balamut** | Benzetim Programlama | 2026

</div>
