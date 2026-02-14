import numpy as np

# Bu dosya uygulamanın yapılandırma ayarlarını ve sabitlerini içerir.

# Varsayılan Kaynak Koordinatları (Kalibrasyon ile ezilir)
# SOURCE = np.array([[1252, 787], [2298, 803], [5039, 2159], [-550, 2159]])

# Hedef Dönüşüm Boyutları (Metre cinsinden varsayım: 25m genişlik, 250m uzunluk)
TARGET_WIDTH = 25
TARGET_HEIGHT = 250

TARGET = np.array(
    [
        [0, 0],
        [TARGET_WIDTH - 1, 0],
        [TARGET_WIDTH - 1, TARGET_HEIGHT - 1],
        [0, TARGET_HEIGHT - 1],
    ]
)

# Araç Sınıfı ID'leri (COCO Veriseti): araba(2), motosiklet(3), otobüs(5), kamyon(7)
SELECTED_CLASS_IDS = [2, 3, 5, 7]
