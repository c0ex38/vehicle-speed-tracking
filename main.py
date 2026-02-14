import argparse
from speed_tracker.tracker import VehicleSpeedTracker
from speed_tracker.calibration import CalibrationWidget

# Bu dosya uygulamanın giriş noktasıdır. 
# Komut satırı argümanlarını işler ve araç takip sistemini başlatır.

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Araç Hız Takip Sistemi")
    parser.add_argument(
        "--source_video_path",
        required=True,
        help="Kaynak video dosyasının yolu",
        type=str,
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    
    # İnteraktif Kalibrasyon (Nokta Seçimi)
    print("Kalibrasyon başlıyor... Lütfen ilk karede 4 nokta seçin.")
    calibrator = CalibrationWidget(source_video_path=args.source_video_path)
    source_points = calibrator.select_points()
    
    print(f"Kalibrasyon tamamlandı. Noktalar: {source_points}")

    tracker = VehicleSpeedTracker(
        source_video_path=args.source_video_path,
        source_polygon=source_points
    )
    tracker.process_video()
