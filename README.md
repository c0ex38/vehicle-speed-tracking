# 🚗 Araç Hız Takip ve Analiz Sistemi

Bu proje, Python ve Bilgisayarlı Görü (Computer Vision) teknikleri kullanarak araçları tespit eden, takip eden, hızlarını ölçen ve detaylı trafik analizi yapan gelişmiş bir sistemdir.

## 🌟 Özellikler

*   **🔍 Araç Tespiti ve Takibi:** YOLOv8n modeli ile araçları (araba, motosiklet, otobüs, kamyon) algılar ve `ByteTrack` algoritması ile kesintisiz takip eder.
*   **🏎️ Hız Hesaplama:** Perspektif dönüşümü (Perspective Transform) kullanarak görüntüdeki piksel hareketlerini gerçek dünya hızına (km/s) dönüştürür.
*   **🤖 Hibrit Kalibrasyon:**
    *   **Otomatik:** Yol şeritlerini analiz ederek kalibrasyon noktalarını otomatik bulmaya çalışır.
    *   **Manuel:** Kullanıcı, görsel arayüz üzerinden noktaları sürükleyip bırakarak ince ayar yapabilir.
*   **🔥 Trafik Isı Haritası (Heatmap):** Araçların yoğunlaştığı bölgeleri görselleştiren dinamik bir ısı haritası sunar.
*   **📊 Excel Raporlama:** Tespit edilen her aracın ID'sini, sınıfını, maksimum hızını ve zaman damgasını `traffic_report.csv` dosyasına kaydeder.
*   **🚧 Hız İhlal Uyarısı:** Belirlenen hız limitini aşan araçlar için görsel uyarı ("YAVAS!") verir.
*   **🔢 Araç Sayacı:** Bölgeden geçen toplam araç sayısını canlı olarak gösterir.
*   **🇹🇷 Tamamen Türkçe:** Tüm arayüz, mesajlar ve kod içi dökümantasyon Türkçe'dir.

## 🛠️ Kurulum

1.  Gerekli kütüphaneleri yükleyin:
    ```bash
    pip install -r requirements.txt
    ```
    *(Eğer requirements.txt yoksa: `pip install ultralytics supervision opencv-python numpy`)*

2.  Projeyi indirin veya kopyalayın.

## 🚀 Kullanım

Sistemi başlatmak için `main.py` dosyasını video kaynağınızla birlikte çalıştırın:

```bash
python main.py --source_video_path vehicles.mp4
```

### Adım Adım Çalışma Mantığı:
1.  **Kalibrasyon:** Program açıldığında ilk video karesini gösterir.
    *   Sistem otomatik olarak 4 nokta (yolun köşeleri) bulmaya çalışır.
    *   Eğer noktalar doğru değilse, **mouse ile sürükleyerek** düzeltebilirsiniz.
    *   Hazır olduğunuzda `Enter` tuşuna basarak analizi başlatın.
2.  **Analiz:** Video işlenirken araçlar çerçeve içine alınır, hızları yazılır ve ısı haritası oluşur.
    *   Çıkış yapmak için `q` tuşuna basabilirsiniz.
3.  **Sonuç:**
    *   İşlenmiş video `output.mp4` olarak kaydedilir.
    *   Trafik verileri `traffic_report.csv` dosyasına yazılır.

## 🎥 Örnek Çıktı

Analiz sonrasında oluşan videoyu izlemek için aşağıdaki dosyaya tıklayabilirsiniz:
[Örnek Çıktı Videosunu İzle (output.mp4)](./output.mp4)

*(Not: GitHub önizlemesinde çalışmayabilir, dosyayı indirip oynatmanız önerilir.)*

## 📂 Proje Yapısı

*   `main.py`: Uygulamanın giriş noktası.
*   `speed_tracker/`:
    *   `tracker.py`: Ana takip ve analiz mantığı.
    *   `calibration.py`: Otomatik ve manuel kalibrasyon arayüzü.
    *   `transformer.py`: Perspektif dönüşüm işlemleri.
    *   `report.py`: CSV/Excel raporlama modülü.
    *   `config.py`: Sabit ayarlar (hedef boyutlar vb.).

## ⚠️ Notlar
*   Hız hesaplamasının doğru olması için kalibrasyon noktalarının (seçilen 4 nokta) gerçek dünyada bir dikdörtgen oluşturacak şekilde seçilmesi önemlidir.
*   Varsayılan yol genişliği 25 metre, uzunluğu 250 metre olarak kabul edilmiştir (`config.py` içinde düzenlenebilir).

---
*Geliştirici: Çağrı Özay*
