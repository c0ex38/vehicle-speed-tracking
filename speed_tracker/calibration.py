import cv2
import numpy as np
import supervision as sv

# Bu dosya, perspektif düzeltmesi için gerekli olan 4 noktanın 
# (manuel veya otomatik olarak) seçimini yönetir.

class CalibrationWidget:
    def __init__(self, source_video_path: str):
        self.source_video_path = source_video_path
        self.points = []
        self.window_name = "Kalibrasyon - Noktalari surukleyerek duzeltin. Onaylamak icin ENTER'a basin."
        self.drag_point_idx = -1
        
        # Başlangıçta noktaları otomatik algıla
        try:
            print("Otomatik kalibrasyon deneniyor...")
            self.points = self._detect_lanes()
            print(f"Otomatik algılanan noktalar: {self.points}")
        except Exception as e:
            print(f"Otomatik kalibrasyon başarısız: {e}")
            self.points = []

    def _detect_lanes(self) -> list:
        video_info = sv.VideoInfo.from_video_path(self.source_video_path)
        generator = sv.get_video_frames_generator(self.source_video_path)
        frame = next(generator)
        if frame is None:
            return []

        height, width = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)

        # İlgi Alanı (Region of Interest - Alt yarım yamuk)
        mask = np.zeros_like(edges)
        polygon = np.array([[
            (0, height),
            (width, height),
            (width, int(height * 0.5)),
            (0, int(height * 0.5))
        ]], np.int32)
        cv2.fillPoly(mask, polygon, 255)
        masked_edges = cv2.bitwise_and(edges, mask)

        lines = cv2.HoughLinesP(masked_edges, 1, np.pi/180, 50, minLineLength=50, maxLineGap=50)
        
        if lines is None:
            return []

        left_lines = []
        right_lines = []

        for line in lines:
            x1, y1, x2, y2 = line[0]
            if x2 == x1: continue
            slope = (y2 - y1) / (x2 - x1)
            
            # Eğime göre filtrele (Tipik yol görünümü için ayarlandı)
            if -1.5 < slope < -0.3: # Sol şerit
                 left_lines.append(line[0])
            elif 0.3 < slope < 1.5: # Sağ şerit
                 right_lines.append(line[0])

        def average_line(line_group):
            if not line_group: return None
            x_coords = []
            y_coords = []
            for x1, y1, x2, y2 in line_group:
                x_coords.extend([x1, x2])
                y_coords.extend([y1, y2])
            
            poly = np.polyfit(y_coords, x_coords, 1) # x = my + c (dikey çizgiler için y'ye göre x uydurma)
            return poly

        left_poly = average_line(left_lines)
        right_poly = average_line(right_lines)
        
        if left_poly is None or right_poly is None:
             return []

        # Kesişim noktalarını hesapla
        
        y1 = int(height * 0.65) # Üst
        y2 = int(height * 0.95) # Alt

        def get_x(poly, y):
             return int(poly[0] * y + poly[1])
        
        tl = (get_x(left_poly, y1), y1)
        tr = (get_x(right_poly, y1), y1)
        br = (get_x(right_poly, y2), y2)
        bl = (get_x(left_poly, y2), y2)
        
        return [tl, tr, br, bl]

    def _mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            # Sürüklemek için bir noktanın yakınına tıklanıp tıklanmadığını kontrol et
            for i, point in enumerate(self.points):
                if np.linalg.norm(np.array(point) - np.array((x, y))) < 20:
                     self.drag_point_idx = i
                     return
            
            # Manuel mod ise (nokta yoksa), nokta ekle
            if len(self.points) < 4 and self.drag_point_idx == -1:
                self.points.append((x, y))
                
        elif event == cv2.EVENT_MOUSEMOVE:
             if self.drag_point_idx != -1:
                 self.points[self.drag_point_idx] = (x, y)
                 
        elif event == cv2.EVENT_LBUTTONUP:
             self.drag_point_idx = -1

    def select_points(self) -> np.ndarray:
        video_info = sv.VideoInfo.from_video_path(self.source_video_path)
        generator = sv.get_video_frames_generator(self.source_video_path)
        
        # İlk kareyi al
        frame = next(generator)
        if frame is None:
            raise ValueError("Video dosyası okunamadı")

        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self._mouse_callback)

        print("Lütfen 4 nokta seçin: Sol-Üst, Sağ-Üst, Sağ-Alt, Sol-Alt")
        print("Seçimi onaylamak için 'q' veya 'Enter' tuşuna basın.")

        while True:
            display_frame = frame.copy()
            
            # Noktaları çiz
            for i, point in enumerate(self.points):
                color = (0, 255, 0) if i == self.drag_point_idx else (0, 0, 255)
                cv2.circle(display_frame, point, 8, color, -1)
                cv2.putText(display_frame, str(i+1), (point[0]+10, point[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Noktalar varsa çokgeni çiz
            if len(self.points) > 1:
                # Numpy dizisine dönüştür
                pts = np.array(self.points, np.int32).reshape((-1, 1, 2))
                is_closed = len(self.points) == 4
                cv2.polylines(display_frame, [pts], isClosed=is_closed, color=(0, 255, 0), thickness=2)

            # Metni çiz
            text = f"Noktalar: {len(self.points)}/4"
            if len(self.points) == 4:
                text += " - Duzeltmek icin surukleyin. Baslamak icin ENTER."
            else:
                text += " - 4 noktayi manuel secin."
            
            cv2.putText(display_frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

            cv2.imshow(self.window_name, display_frame)
            key = cv2.waitKey(1)
            
            if key == 13: # Enter tuşu
                if len(self.points) == 4:
                    break
                else:
                    print("Devam etmeden önce lütfen tam 4 nokta seçin.")
            elif key == ord('q'):
                print("Kalibrasyon iptal edildi.")
                cv2.destroyAllWindows()
                exit()
            elif key == ord('r'): # Sıfırla
                self.points = []

        cv2.destroyAllWindows()
        return np.array(self.points)
