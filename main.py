"""
Main Face Tracking Application
Integrates detection, recognition, tracking, and logging
"""
import cv2
import numpy as np
import json
import time
from pathlib import Path
import logging

from detector import FaceDetector
from recognizer import FaceRecognizer
from tracker import FaceTracker
from database import DatabaseManager
from logger import LogManager


class FaceTrackingSystem:
    """Main face tracking system"""
    
    def __init__(self, config_path='config.json'):
        """
        Initialize face tracking system
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        # Initialize logging FIRST
        self.log_manager = LogManager(
            log_file=self.config['logging']['log_file'],
            image_dir=self.config['logging']['image_dir'],
            log_level=self.config['logging']['log_level']
        )
        
        self.logger = logging.getLogger('FaceTracker')
        self.logger.info("Initializing Face Tracking System...")
        
        # Initialize components
        self.detector = FaceDetector(
            model_path=self.config['detection']['face_model'],
            confidence_threshold=self.config['detection']['confidence_threshold']
        )
        
        self.recognizer = FaceRecognizer(
            model_name=self.config['recognition']['model_name'],
            similarity_threshold=self.config['recognition']['similarity_threshold']
        )
        
        self.tracker = FaceTracker(
            max_disappeared=self.config['tracking']['max_disappeared'],
            max_distance=self.config['tracking']['max_distance']
        )
        
        self.db = DatabaseManager(self.config['database']['path'])
        
        # Load existing faces from database
        self.known_embeddings = {}
        self.load_known_faces()
        
        # Frame skip counter
        self.frame_count = 0
        self.skip_frames = self.config['detection']['skip_frames']
        
        # Last processed detections
        self.last_detections = []
        self.last_face_ids = []
        
        self.logger = logging.getLogger('FaceTracker')
        self.logger.info("Face Tracking System initialized")
    
    def load_known_faces(self):
        """Load all registered faces from database"""
        faces = self.db.get_all_faces()
        for face in faces:
            embedding = np.frombuffer(face.embedding, dtype=np.float32)
            self.known_embeddings[face.face_id] = embedding
        
        self.logger.info(f"Loaded {len(self.known_embeddings)} known faces from database")
    
    def generate_face_id(self):
        """Generate unique face ID"""
        return f"FACE_{len(self.known_embeddings) + 1:04d}"
    
    def process_frame(self, frame):
        """
        Process a single frame
        
        Args:
            frame: Input video frame
            
        Returns:
            Annotated frame
        """
        self.frame_count += 1
        
        # Perform detection only on specified frames
        if self.frame_count % (self.skip_frames + 1) == 0:
            # Detect faces
            detections = self.detector.detect_faces(frame)
            face_ids = []
            
            # Process each detection
            for detection in detections:
                face_img = self.detector.crop_face(frame, detection)
                
                # Generate embedding
                embedding = self.recognizer.get_embedding(face_img)
                
                if embedding is not None:
                    # Try to match with known faces
                    matched_id, confidence = self.recognizer.match_face(
                        embedding, 
                        self.known_embeddings
                    )
                    
                    if matched_id:
                        # Known face
                        face_ids.append(matched_id)
                        self.db.update_face_last_seen(matched_id)
                        self.log_manager.log_event(
                            matched_id, 
                            'recognition', 
                            confidence=confidence
                        )
                    else:
                        # New face - register
                        new_face_id = self.generate_face_id()
                        self.known_embeddings[new_face_id] = embedding
                        self.db.add_face(new_face_id, embedding)
                        face_ids.append(new_face_id)
                        
                        # Log registration
                        self.log_manager.log_event(
                            new_face_id, 
                            'registration', 
                            confidence=1.0
                        )
                        self.log_manager.log_embedding_generation(new_face_id, True)
                else:
                    face_ids.append(None)
                    self.log_manager.log_embedding_generation("unknown", False)
            
            self.last_detections = detections
            self.last_face_ids = face_ids
        
        # Update tracker (every frame)
        tracking_results = self.tracker.update(self.last_detections, self.last_face_ids)
        
        # Process tracking events
        for track_id, track_info in tracking_results.items():
            face_id = track_info['face_id']
            bbox = track_info['bbox']
            event = track_info['event']
            
            # Handle entry/exit events
            if event in ['entry', 'exit'] and face_id:
                # Get face image
                if bbox and event == 'entry':
                    face_img = self.detector.crop_face(frame, (*bbox, 1.0))
                    image_path = self.log_manager.save_face_image(
                        face_img, 
                        face_id, 
                        event
                    )
                    
                    # Log to database
                    self.db.add_event(face_id, event, image_path)
                    
                    # Log event
                    self.log_manager.log_event(
                        face_id, 
                        event, 
                        confidence=1.0, 
                        image_path=image_path
                    )
                
                elif event == 'exit':
                    # For exit, we don't have current frame face, log without image
                    self.db.add_event(face_id, event, 'exit_event')
                    self.log_manager.log_event(face_id, event, confidence=1.0)
        
        # Draw annotations on frame
        annotated_frame = self.draw_annotations(frame, tracking_results)
        
        return annotated_frame
    
    def draw_annotations(self, frame, tracking_results):
        """Draw bounding boxes and labels on frame"""
        annotated = frame.copy()
        
        for track_id, track_info in tracking_results.items():
            face_id = track_info['face_id']
            bbox = track_info['bbox']
            event = track_info['event']
            
            if bbox:
                x1, y1, x2, y2 = bbox
                
                # Choose color based on event
                if event == 'entry':
                    color = (0, 255, 0)  # Green for entry
                elif event == 'exit':
                    color = (0, 0, 255)  # Red for exit
                else:
                    color = (255, 0, 0)  # Blue for tracking
                
                # Draw bounding box
                cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                
                # Draw label
                label = f"{face_id}"
                if event:
                    label += f" [{event.upper()}]"
                
                label_y = y1 - 10 if y1 > 30 else y1 + 20
                cv2.putText(
                    annotated, 
                    label, 
                    (x1, label_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )
        
        # Draw statistics
        unique_count = self.db.get_unique_visitor_count()
        stats_text = f"Unique Visitors: {unique_count}"
        cv2.putText(
            annotated,
            stats_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 255),
            2
        )
        
        return annotated
    
    def run(self, video_source=None):
        """
        Run face tracking on video stream
        
        Args:
            video_source: Path to video file or RTSP URL (None uses config)
        """
        # Determine video source
        if video_source is None:
            if self.config['video']['use_rtsp']:
                video_source = self.config['video']['rtsp_url']
            else:
                video_source = self.config['video']['source']
        
        self.logger.info(f"Starting face tracking on: {video_source}")
        
        # Open video capture
        cap = cv2.VideoCapture(video_source)
        
        if not cap.isOpened():
            self.logger.error(f"Failed to open video source: {video_source}")
            return
        
        # Video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        self.logger.info(f"Video: {width}x{height} @ {fps} FPS")
        
        # Optional: Setup video writer
        out = None
        if self.config['display']['save_output']:
            output_path = self.config['display']['output_path']
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        # Processing loop
        frame_num = 0
        start_time = time.time()
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    self.logger.info("End of video stream")
                    break
                
                frame_num += 1
                
                # Process frame
                annotated_frame = self.process_frame(frame)
                
                # Save output video
                if out:
                    out.write(annotated_frame)
                
                # Display
                if self.config['display']['show_video']:
                    cv2.imshow('Face Tracking System', annotated_frame)
                    
                    # Check for exit
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        self.logger.info("User interrupted")
                        break
                
                # Log progress
                if frame_num % 100 == 0:
                    elapsed = time.time() - start_time
                    fps_actual = frame_num / elapsed
                    unique_count = self.db.get_unique_visitor_count()
                    self.logger.info(
                        f"Processed {frame_num} frames | "
                        f"FPS: {fps_actual:.2f} | "
                        f"Unique visitors: {unique_count}"
                    )
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        
        finally:
            # Cleanup
            cap.release()
            if out:
                out.release()
            cv2.destroyAllWindows()
            
            # Final statistics
            elapsed = time.time() - start_time
            unique_count = self.db.get_unique_visitor_count()
            
            self.logger.info("=" * 50)
            self.logger.info("FACE TRACKING SESSION COMPLETE")
            self.logger.info(f"Total frames processed: {frame_num}")
            self.logger.info(f"Total time: {elapsed:.2f} seconds")
            self.logger.info(f"Average FPS: {frame_num / elapsed:.2f}")
            self.logger.info(f"Unique visitors detected: {unique_count}")
            self.logger.info("=" * 50)
    
    def close(self):
        """Cleanup resources"""
        self.db.close()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Face Tracking System')
    parser.add_argument(
        '--config', 
        type=str, 
        default='config.json',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--video', 
        type=str, 
        default=None,
        help='Path to video file or RTSP URL (overrides config)'
    )
    
    args = parser.parse_args()
    
    # Initialize system
    system = FaceTrackingSystem(args.config)
    
    try:
        # Run tracking
        system.run(args.video)
    finally:
        # Cleanup
        system.close()


if __name__ == '__main__':
    main()