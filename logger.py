"""
Logging Utility Module
Handles file logging and image storage
"""
import os
import cv2
import logging
from datetime import datetime
from pathlib import Path


class LogManager:
    """Manager for system logging and image storage"""
    
    def __init__(self, log_file='logs/events.log', image_dir='logs/entries', log_level='INFO'):
        """
        Initialize logging manager
        
        Args:
            log_file: Path to log file
            image_dir: Directory for storing face images
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.log_file = log_file
        self.image_dir = image_dir
        
        # Create directories
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        Path(image_dir).mkdir(parents=True, exist_ok=True)
        
        # Setup file logging
        self.setup_logging(log_level)
        
        self.logger = logging.getLogger('FaceTracker')
    
    def setup_logging(self, log_level):
        """Setup logging configuration"""
        # Clear existing handlers
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # Configure logging
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
    
    def save_face_image(self, face_img, face_id, event_type):
        """
        Save cropped face image with timestamp
        
        Args:
            face_img: Face image to save
            face_id: Unique face identifier
            event_type: 'entry' or 'exit'
            
        Returns:
            Path to saved image
        """
        # Create date-based subdirectory
        today = datetime.now().strftime('%Y-%m-%d')
        date_dir = os.path.join(self.image_dir, today)
        Path(date_dir).mkdir(parents=True, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%H-%M-%S-%f')
        filename = f"{face_id}_{event_type}_{timestamp}.jpg"
        filepath = os.path.join(date_dir, filename)
        
        # Save image
        cv2.imwrite(filepath, face_img)
        self.logger.info(f"Saved face image: {filepath}")
        
        return filepath
    
    def log_event(self, face_id, event_type, confidence=1.0, image_path=None):
        """
        Log a face tracking event
        
        Args:
            face_id: Face identifier
            event_type: 'entry', 'exit', 'registration', 'recognition'
            confidence: Recognition confidence score
            image_path: Path to saved image
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        
        log_message = (
            f"EVENT: {event_type.upper()} | "
            f"Face ID: {face_id} | "
            f"Confidence: {confidence:.3f} | "
            f"Time: {timestamp}"
        )
        
        if image_path:
            log_message += f" | Image: {image_path}"
        
        if event_type == 'entry':
            self.logger.info(f"[ENTRY] {log_message}")
        elif event_type == 'exit':
            self.logger.info(f"[EXIT] {log_message}")
        elif event_type == 'registration':
            self.logger.info(f"[NEW FACE REGISTERED] {log_message}")
    
    def log_system_event(self, message, level='INFO'):
        """
        Log general system event
        
        Args:
            message: Log message
            level: Log level (INFO, WARNING, ERROR, DEBUG)
        """
        log_func = getattr(self.logger, level.lower())
        log_func(message)
    
    def log_embedding_generation(self, face_id, success=True):
        """Log embedding generation event"""
        if success:
            self.logger.debug(f"Generated embedding for face: {face_id}")
        else:
            self.logger.warning(f"Failed to generate embedding for face: {face_id}")
    
    def log_tracking_status(self, active_tracks, unique_count):
        """Log current tracking status"""
        self.logger.debug(
            f"Tracking status: {len(active_tracks)} active tracks | "
            f"{unique_count} unique visitors"
        )