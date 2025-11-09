"""
Face Tracking Module
Tracks faces across frames and detects entry/exit events
"""
import numpy as np
from collections import OrderedDict
import logging

logger = logging.getLogger(__name__)


class CentroidTracker:
    """
    Centroid-based object tracker for tracking faces across frames
    """
    
    def __init__(self, max_disappeared=30, max_distance=50):
        """
        Initialize centroid tracker
        
        Args:
            max_disappeared: Max frames an object can disappear before being deregistered
            max_distance: Max distance for matching centroids (in pixels)
        """
        self.next_object_id = 0
        self.objects = OrderedDict()  # {object_id: centroid}
        self.disappeared = OrderedDict()  # {object_id: disappeared_count}
        self.bboxes = OrderedDict()  # {object_id: bbox}
        
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
    
    def register(self, centroid, bbox):
        """Register a new object with next available ID"""
        self.objects[self.next_object_id] = centroid
        self.disappeared[self.next_object_id] = 0
        self.bboxes[self.next_object_id] = bbox
        self.next_object_id += 1
    
    def deregister(self, object_id):
        """Remove an object from tracking"""
        del self.objects[object_id]
        del self.disappeared[object_id]
        del self.bboxes[object_id]
    
    def update(self, detections):
        """
        Update tracker with new detections
        
        Args:
            detections: List of bounding boxes [(x1, y1, x2, y2, confidence), ...]
            
        Returns:
            Dictionary of {object_id: (centroid, bbox)}
        """
        # If no detections, mark all as disappeared
        if len(detections) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                
                # Deregister if disappeared too long
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            
            return self.objects.copy()
        
        # Compute centroids of input detections
        input_centroids = np.zeros((len(detections), 2), dtype="int")
        input_bboxes = []
        
        for i, (x1, y1, x2, y2, *_) in enumerate(detections):
            cx = int((x1 + x2) / 2.0)
            cy = int((y1 + y2) / 2.0)
            input_centroids[i] = (cx, cy)
            input_bboxes.append((x1, y1, x2, y2))
        
        # If no objects currently being tracked, register all
        if len(self.objects) == 0:
            for i in range(len(input_centroids)):
                self.register(input_centroids[i], input_bboxes[i])
        
        else:
            # Match existing objects with new detections
            object_ids = list(self.objects.keys())
            object_centroids = list(self.objects.values())
            
            # Compute distance matrix
            D = np.zeros((len(object_centroids), len(input_centroids)))
            for i, obj_centroid in enumerate(object_centroids):
                for j, input_centroid in enumerate(input_centroids):
                    D[i, j] = np.linalg.norm(obj_centroid - input_centroid)
            
            # Match using minimum distance
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]
            
            used_rows = set()
            used_cols = set()
            
            # Match existing objects to new detections
            for (row, col) in zip(rows, cols):
                if row in used_rows or col in used_cols:
                    continue
                
                # Check if distance is within threshold
                if D[row, col] > self.max_distance:
                    continue
                
                object_id = object_ids[row]
                self.objects[object_id] = input_centroids[col]
                self.bboxes[object_id] = input_bboxes[col]
                self.disappeared[object_id] = 0
                
                used_rows.add(row)
                used_cols.add(col)
            
            # Handle unmatched objects (disappeared)
            unused_rows = set(range(D.shape[0])) - used_rows
            for row in unused_rows:
                object_id = object_ids[row]
                self.disappeared[object_id] += 1
                
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            
            # Register new objects
            unused_cols = set(range(D.shape[1])) - used_cols
            for col in unused_cols:
                self.register(input_centroids[col], input_bboxes[col])
        
        return self.objects.copy()
    
    def get_bbox(self, object_id):
        """Get bounding box for a tracked object"""
        return self.bboxes.get(object_id, None)
    
    def get_all_tracked_objects(self):
        """Get all currently tracked objects with their bboxes"""
        result = {}
        for object_id in self.objects.keys():
            result[object_id] = {
                'centroid': self.objects[object_id],
                'bbox': self.bboxes[object_id]
            }
        return result


class FaceTracker:
    """
    High-level face tracker that manages face IDs and entry/exit events
    """
    
    def __init__(self, max_disappeared=30, max_distance=50):
        """
        Initialize face tracker
        
        Args:
            max_disappeared: Max frames before deregistering
            max_distance: Max distance for centroid matching
        """
        self.tracker = CentroidTracker(max_disappeared, max_distance)
        self.track_to_face = {}  # {track_id: face_id}
        self.face_to_track = {}  # {face_id: track_id}
        self.active_tracks = set()
        self.previous_tracks = set()
    
    def update(self, detections, face_ids):
        """
        Update tracker with new detections and their face IDs
        
        Args:
            detections: List of bounding boxes
            face_ids: List of corresponding face IDs (or None for unknown)
            
        Returns:
            Dictionary of {track_id: {'face_id': face_id, 'bbox': bbox, 'event': event}}
            where event can be 'entry', 'exit', or None
        """
        # Update centroid tracker
        tracked_objects = self.tracker.update(detections)
        
        # Get current track IDs
        current_tracks = set(tracked_objects.keys())
        
        # Detect new entries
        new_tracks = current_tracks - self.previous_tracks
        
        # Detect exits
        exited_tracks = self.previous_tracks - current_tracks
        
        result = {}
        
        # Process current tracks
        for i, track_id in enumerate(current_tracks):
            bbox = self.tracker.get_bbox(track_id)
            face_id = face_ids[i] if i < len(face_ids) else None
            
            # Associate track with face_id
            if face_id:
                self.track_to_face[track_id] = face_id
                self.face_to_track[face_id] = track_id
            
            # Determine event
            event = None
            if track_id in new_tracks:
                event = 'entry'
                logger.info(f"Face entry detected: track_id={track_id}, face_id={face_id}")
            
            result[track_id] = {
                'face_id': self.track_to_face.get(track_id, face_id),
                'bbox': bbox,
                'event': event
            }
        
        # Process exits
        for track_id in exited_tracks:
            face_id = self.track_to_face.get(track_id, f"unknown_{track_id}")
            logger.info(f"Face exit detected: track_id={track_id}, face_id={face_id}")
            
            result[track_id] = {
                'face_id': face_id,
                'bbox': None,
                'event': 'exit'
            }
            
            # Clean up mappings
            if track_id in self.track_to_face:
                del self.track_to_face[track_id]
            if face_id in self.face_to_track:
                del self.face_to_track[face_id]
        
        self.previous_tracks = current_tracks
        return result