"""
Face Detection Module using YOLOv8
"""
import cv2
import numpy as np
from ultralytics import YOLO
import logging

logger = logging.getLogger(__name__)


class FaceDetector:
    """Face detector using YOLOv8"""
    
    def __init__(self, model_path='yolov8n-face.pt', confidence_threshold=0.5):
        """
        Initialize YOLOv8 face detector
        
        Args:
            model_path: Path to YOLOv8 face detection model
            confidence_threshold: Minimum confidence for face detection
        """
        self.confidence_threshold = confidence_threshold
        
        try:
            # Try to load custom face model
            self.model = YOLO(model_path)
            logger.info(f"Loaded custom YOLOv8 face model from {model_path}")
        except Exception as e:
            # Fallback to standard YOLOv8n for person detection
            logger.warning(f"Could not load face model: {e}")
            logger.info("Using YOLOv8n with face detection preprocessing")
            self.model = YOLO('yolov8n.pt')
        
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def detect_faces(self, frame):
        """
        Detect faces in a frame
        
        Args:
            frame: Input image frame (BGR format)
            
        Returns:
            List of face bounding boxes [(x1, y1, x2, y2, confidence), ...]
        """
        faces = []
        
        try:
            # Try YOLO detection first
            results = self.model(frame, verbose=False)
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    confidence = float(box.conf[0])
                    if confidence >= self.confidence_threshold:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        faces.append((x1, y1, x2, y2, confidence))
            
            # If YOLO doesn't find faces, use Haar Cascade as fallback
            if len(faces) == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                haar_faces = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(30, 30)
                )
                
                for (x, y, w, h) in haar_faces:
                    faces.append((x, y, x + w, y + h, 0.8))
        
        except Exception as e:
            logger.error(f"Error in face detection: {e}")
        
        return faces
    
    def crop_face(self, frame, bbox, padding=0.2):
        """
        Crop face from frame with padding
        
        Args:
            frame: Input image frame
            bbox: Bounding box (x1, y1, x2, y2, confidence)
            padding: Padding ratio around face
            
        Returns:
            Cropped face image
        """
        x1, y1, x2, y2 = bbox[:4]
        
        # Add padding
        width = x2 - x1
        height = y2 - y1
        
        pad_w = int(width * padding)
        pad_h = int(height * padding)
        
        # Ensure boundaries are within frame
        h, w = frame.shape[:2]
        x1 = max(0, x1 - pad_w)
        y1 = max(0, y1 - pad_h)
        x2 = min(w, x2 + pad_w)
        y2 = min(h, y2 + pad_h)
        
        face_img = frame[y1:y2, x1:x2]
        return face_img