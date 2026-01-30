import cv2
import numpy as np
from ultralytics import YOLO
import time
from typing import Dict, Any, Tuple

class CowDetector:
    def __init__(self, model_path='backend/yolov8n.pt'):
        print(f"Загрузка модели {model_path}...")
        self.model = YOLO(model_path)
        self.class_names = self.model.names
        self.cow_class_id = 19
        print("Модель загружена успешно!")
    
    def detect_and_count(self, image_file, confidence_threshold=0.25) -> Tuple[Dict[str, Any], np.ndarray]:
        start_time = time.time()
        
        file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError("Не удалось загрузить изображение")
                
        results = self.model(image, conf=confidence_threshold, verbose=False)
        result = results[0]
        
        boxes = result.boxes.xyxy.cpu().numpy() if result.boxes is not None else np.array([])
        confidences = result.boxes.conf.cpu().numpy() if result.boxes is not None else np.array([])
        class_ids = result.boxes.cls.cpu().numpy() if result.boxes is not None else np.array([])
        
        cow_indices = np.where(class_ids == self.cow_class_id)[0] if len(class_ids) > 0 else np.array([])
        cow_count = len(cow_indices)
        
        bounding_boxes = []
        for idx in cow_indices:
            x1, y1, x2, y2 = boxes[idx]
            confidence = confidences[idx]
            
            bounding_boxes.append({
                'x1': float(x1), 'y1': float(y1),
                'x2': float(x2), 'y2': float(y2),
                'confidence': float(confidence),
                'width': float(x2 - x1),
                'height': float(y2 - y1)
            })
            
            cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            
            label = f"Cow: {confidence:.2f}"
            cv2.putText(image, label, (int(x1), int(y1) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        counter_text = f"Cows detected: {cow_count}"
        cv2.putText(image, counter_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        processing_time = time.time() - start_time
        
        avg_confidence = 0
        if cow_count > 0:
            avg_confidence = float(np.mean(confidences[cow_indices]))
        
        detection_results = {
            'total_objects': len(boxes),
            'cow_count': cow_count,
            'bounding_boxes': bounding_boxes,
            'processing_time': round(processing_time, 3),
            'average_confidence': round(avg_confidence, 3),
            'image_size': {
                'width': image.shape[1],
                'height': image.shape[0]
            }
        }
        
        return detection_results, image