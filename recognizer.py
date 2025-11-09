"""
Face Recognition Module - Using OpenCV-based features
"""
import numpy as np
import cv2
import logging

logger = logging.getLogger(__name__)


class FaceRecognizer:
    """Face recognition using OpenCV-based feature extraction"""
    
    def __init__(self, model_name='opencv', similarity_threshold=0.6):
        """Initialize face recognizer with OpenCV backend"""
        self.similarity_threshold = similarity_threshold
        self.feature_size = 128
        logger.info("Using OpenCV-based face recognition (simple feature extraction)")
    
    def get_embedding(self, face_img):
        """
        Generate embedding for a face image
        Uses histogram-based features for simplicity
        """
        try:
            if face_img is None or face_img.size == 0:
                logger.warning("Empty face image provided")
                return None
            
            # Resize to standard size
            face_resized = cv2.resize(face_img, (128, 128))
            
            # Convert to grayscale if needed
            if len(face_resized.shape) == 3:
                gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_resized
            
            # Apply histogram equalization for better features
            gray = cv2.equalizeHist(gray)
            
            # Extract multiple features
            features = []
            
            # 1. Histogram features
            hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
            features.append(hist.flatten())
            
            # 2. Edge features using Sobel
            sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            edge_hist = cv2.calcHist([np.abs(sobelx + sobely).astype(np.uint8)], 
                                     [0], None, [32], [0, 256])
            features.append(edge_hist.flatten())
            
            # 3. Local Binary Pattern-like features
            lbp_hist = self._simple_lbp(gray)
            features.append(lbp_hist)
            
            # Concatenate all features
            embedding = np.concatenate(features)
            
            # Normalize
            embedding = embedding / (np.linalg.norm(embedding) + 1e-7)
            
            # Resize to fixed dimension
            if len(embedding) > self.feature_size:
                embedding = embedding[:self.feature_size]
            else:
                embedding = np.pad(embedding, (0, self.feature_size - len(embedding)))
            
            return embedding.astype(np.float32)
        
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def _simple_lbp(self, gray):
        """Simple Local Binary Pattern features"""
        try:
            h, w = gray.shape
            lbp = np.zeros_like(gray)
            
            # Compute simple LBP
            for i in range(1, h-1):
                for j in range(1, w-1):
                    center = gray[i, j]
                    code = 0
                    code |= (gray[i-1, j-1] >= center) << 7
                    code |= (gray[i-1, j] >= center) << 6
                    code |= (gray[i-1, j+1] >= center) << 5
                    code |= (gray[i, j+1] >= center) << 4
                    code |= (gray[i+1, j+1] >= center) << 3
                    code |= (gray[i+1, j] >= center) << 2
                    code |= (gray[i+1, j-1] >= center) << 1
                    code |= (gray[i, j-1] >= center) << 0
                    lbp[i, j] = code
            
            # Compute histogram
            hist = cv2.calcHist([lbp], [0], None, [32], [0, 256])
            return hist.flatten()
        except:
            return np.zeros(32)
    
    def compare_embeddings(self, embedding1, embedding2):
        """
        Compare two face embeddings using cosine similarity
        """
        if embedding1 is None or embedding2 is None:
            return 0.0
        
        # Ensure same shape
        if embedding1.shape != embedding2.shape:
            return 0.0
        
        # Compute cosine similarity
        similarity = np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2) + 1e-7
        )
        return float(np.clip(similarity, 0, 1))
    
    def match_face(self, query_embedding, known_embeddings):
        """
        Find best match for query embedding from known embeddings
        """
        if query_embedding is None or not known_embeddings:
            return None, 0.0
        
        best_match = None
        best_score = 0.0
        
        for face_id, known_embedding in known_embeddings.items():
            similarity = self.compare_embeddings(query_embedding, known_embedding)
            
            if similarity > best_score:
                best_score = similarity
                best_match = face_id
        
        # Check if best match exceeds threshold
        if best_score >= self.similarity_threshold:
            return best_match, best_score
        else:
            return None, best_score
    
    def verify_face(self, embedding1, embedding2):
        """
        Verify if two embeddings belong to the same person
        """
        similarity = self.compare_embeddings(embedding1, embedding2)
        return similarity >= self.similarity_threshold