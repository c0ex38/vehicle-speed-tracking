import cv2
import numpy as np
import supervision as sv
from ultralytics import YOLO
from collections import defaultdict, deque
from .config import TARGET, SELECTED_CLASS_IDS
from .transformer import ViewTransformer
from .report import ReportGenerator

# Bu dosya, araç tespiti, takibi, hız hesaplaması ve görselleştirme işlemlerini yapan ana sınıfı içerir.

class VehicleSpeedTracker:
    def __init__(self, source_video_path: str, source_polygon: np.ndarray, target_video_path: str = "output.mp4"):
        self.source_video_path = source_video_path
        self.target_video_path = target_video_path
        self.video_info = sv.VideoInfo.from_video_path(source_video_path)
        self.model = YOLO("yolov8n.pt")
        self.tracker = sv.ByteTrack(frame_rate=self.video_info.fps)
        
        self.thickness = sv.calculate_optimal_line_thickness(self.video_info.resolution_wh)
        self.text_scale = sv.calculate_optimal_text_scale(self.video_info.resolution_wh)
        
        self.box_annotator = sv.BoxAnnotator(thickness=self.thickness, color_lookup=sv.ColorLookup.TRACK)
        self.label_annotator = sv.LabelAnnotator(
            text_scale=self.text_scale,
            text_thickness=self.thickness,
            text_position=sv.Position.BOTTOM_CENTER,
            color_lookup=sv.ColorLookup.TRACK,
        )
        self.trace_annotator = sv.TraceAnnotator(
            thickness=self.thickness,
            trace_length=self.video_info.fps * 2,
            position=sv.Position.BOTTOM_CENTER,
            color_lookup=sv.ColorLookup.TRACK,
        )
        self.heat_map_annotator = sv.HeatMapAnnotator()
        
        # Dinamik kaynak çokgenini kullan
        self.source_polygon = source_polygon
        self.polygon_zone = sv.PolygonZone(polygon=source_polygon)
        self.view_transformer = ViewTransformer(source=source_polygon, target=TARGET)
        
        self.coordinates = defaultdict(lambda: deque(maxlen=self.video_info.fps))
        
        self.selected_classes = SELECTED_CLASS_IDS
        self.speed_limit = 110  # görsel uyarı için km/s sınırı
        self.vehicle_count = 0
        self.counted_ids = set()
        
        # Rapor Oluşturucu
        self.report_generator = ReportGenerator()

    def process_video(self):
        frame_generator = sv.get_video_frames_generator(source_path=self.source_video_path)
        
        print(f"Video işleniyor: {self.source_video_path}")
        print(f"Çıktı şuraya kaydediliyor: {self.target_video_path}")
        print("Durdurmak için 'q' tuşuna basın.")

        try:
            with sv.VideoSink(target_path=self.target_video_path, video_info=self.video_info) as sink:
                for frame in frame_generator:
                    result = self.model(frame, verbose=False)[0]
                    detections = sv.Detections.from_ultralytics(result)
                    
                    # Sınıfları filtrele
                    detections = detections[np.isin(detections.class_id, self.selected_classes)]
                    
                    # Bölgeyi filtrele (ROI)
                    detections = detections[self.polygon_zone.trigger(detections)]
                    
                    # Takip (Tracking)
                    detections = self.tracker.update_with_detections(detections=detections)
                    
                    # Konumları al ve dönüştür
                    points = detections.get_anchors_coordinates(anchor=sv.Position.BOTTOM_CENTER)
                    points = self.view_transformer.transform_positions(points=points).astype(int)
                    
                    labels = []
                    for tracker_id, class_id, [_, y] in zip(detections.tracker_id, detections.class_id, points):
                        self.coordinates[tracker_id].append(y)
                        
                        # Sayma Mantığı
                        if tracker_id not in self.counted_ids:
                            self.counted_ids.add(tracker_id)
                            self.vehicle_count += 1

                        if len(self.coordinates[tracker_id]) < self.video_info.fps / 2:
                            labels.append(f"#{tracker_id}")
                        else:
                            coordinate_start = self.coordinates[tracker_id][-1]
                            coordinate_end = self.coordinates[tracker_id][0]
                            distance = abs(coordinate_start - coordinate_end)
                            time = len(self.coordinates[tracker_id]) / self.video_info.fps
                            speed = distance / time * 3.6
                            
                            if speed < 2:
                                speed = 0
                            
                            # Raporu Güncelle
                            self.report_generator.update_entry(vehicle_id=tracker_id, class_id=class_id, speed=speed)

                            # Hız İhlal Mantığı (Şimdilik sadece görsel)
                            limit_text = " YAVAS!" if speed > self.speed_limit else ""
                            labels.append(f"#{tracker_id} {int(speed)} km/h{limit_text}")

                    # Görselleştirme
                    annotated_frame = frame.copy()
                    
                    # Isı Haritası Katmanını Çiz (Arka planda olması için önce)
                    annotated_frame = self.heat_map_annotator.annotate(
                        scene=annotated_frame,
                        detections=detections
                    )

                    annotated_frame = self.trace_annotator.annotate(scene=annotated_frame, detections=detections)
                    annotated_frame = self.box_annotator.annotate(scene=annotated_frame, detections=detections)
                    annotated_frame = self.label_annotator.annotate(scene=annotated_frame, detections=detections, labels=labels)
                    
                    # Bölge Çokgenini Çiz
                    annotated_frame = sv.draw_polygon(annotated_frame, polygon=self.source_polygon, color=sv.Color.RED)

                    # Sayaç Panelini Çiz
                    text = f"Araclar: {self.vehicle_count}"
                    cv2.putText(
                        annotated_frame,
                        text,
                        (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        2,
                        (0, 0, 0),
                        8,
                        cv2.LINE_AA,
                    )
                    cv2.putText(
                        annotated_frame,
                        text,
                        (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        2,
                        (255, 255, 255),
                        4,
                        cv2.LINE_AA,
                    )

                    sink.write_frame(annotated_frame)
                    cv2.imshow("annotated_frame", annotated_frame)
                    if cv2.waitKey(1) == ord("q"):
                        break
        finally:
            print("Temizleniyor...")
            self.report_generator.save()
            cv2.destroyAllWindows()
