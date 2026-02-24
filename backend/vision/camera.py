import cv2
from ultralytics import YOLO
import time

class FridgeCamera:
    def __init__(self):
        # Load YOLOv8-nano (local weights)
        self.model = YOLO('yolov8n.pt') 
        self.cap = None

    def capture_and_detect(self):
        # macOS AVFOUNDATION backend fix
        self.cap = cv2.VideoCapture(0)
        time.sleep(2) # Warm-up
        
        ret, frame = self.cap.read()
        if not ret:
            self.cap.release()
            return []

        results = self.model(frame)
        detections = []
        
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                name = self.model.names[cls]
                conf = float(box.conf[0])
                
                # Zone assignment logic based on bounding box center
                x1, y1, x2, y2 = box.xyxy[0]
                center_y = (y1 + y2) / 2
                height = frame.shape[0]
                
                if center_y < height / 3:
                    zone = 'back'
                elif center_y < 2 * height / 3:
                    zone = 'middle'
                else:
                    zone = 'front'
                
                detections.append({
                    'name': name,
                    'confidence': conf,
                    'zone': zone
                })
        
        self.cap.release()
        return detections
