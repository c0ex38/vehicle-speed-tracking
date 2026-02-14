import csv
import os
from datetime import datetime

# Bu dosya, araç takip verilerini CSV formatında raporlamak için kullanılır.

class ReportGenerator:
    def __init__(self, output_path: str = "traffic_report.csv"):
        self.output_path = output_path
        self.data_buffer = {} # {id: {'speed': max_speed, 'time': timestamp, 'class': class_id}}
        
        # Başlık yazmak için dosya var mı kontrol et
        if not os.path.exists(output_path):
            with open(output_path, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Timestamp", "Vehicle_ID", "Class_ID", "Max_Speed_KMH"])

    def update_entry(self, vehicle_id: int, class_id: int, speed: float):
        # Bir "oturum" tamponunu simüle ediyoruz. Gerçek bir uygulamada periyodik olarak yazabiliriz.
        # Burada sadece bu oturumda her ID için görülen maksimum hızı takip ediyoruz.
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if vehicle_id not in self.data_buffer:
            self.data_buffer[vehicle_id] = {
                'speed': speed,
                'class': class_id,
                'time': current_time
            }
        else:
            if speed > self.data_buffer[vehicle_id]['speed']:
                self.data_buffer[vehicle_id]['speed'] = speed
                self.data_buffer[vehicle_id]['time'] = current_time

    def save(self):
        if not self.data_buffer:
            return

        print(f"Rapor şuraya kaydediliyor: {self.output_path}...")
        try:
            with open(self.output_path, mode='a', newline='') as file:
                writer = csv.writer(file)
                for vid, info in self.data_buffer.items():
                    writer.writerow([info['time'], vid, info['class'], int(info['speed'])])
            print("Rapor başarıyla kaydedildi.")
            self.data_buffer.clear() # Kayıttan sonra tamponu temizle
        except Exception as e:
            print(f"Rapor kaydedilirken hata oluştu: {e}")
