# System Architecture

## High-Level Overview

```
┌────────────────────────────────────────────────────────────┐
│                    VIDEO INPUT LAYER                        │
│  ┌─────────────┐              ┌──────────────┐            │
│  │ Video File  │              │ RTSP Stream  │            │
│  └──────┬──────┘              └──────┬───────┘            │
│         └─────────────┬───────────────┘                    │
└───────────────────────┼────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│               DETECTION MODULE (detector.py)                │
│  • YOLOv8 Face Detection                                   │
│  • Haar Cascade Fallback                                   │
│  • Configurable Frame Skipping                             │
│  Output: [(x1,y1,x2,y2,conf), ...]                        │
└───────────────────────┬────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│            RECOGNITION MODULE (recognizer.py)               │
│  • OpenCV-based Feature Extraction                         │
│  • Histogram + Edge + LBP Features                         │
│  • 128-dim Embedding Generation                            │
│  • Cosine Similarity Matching                              │
│  Output: embeddings, face_ids                              │
└───────────────────────┬────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│              TRACKING MODULE (tracker.py)                   │
│  • Centroid-based Object Tracking                          │
│  • Face ID Assignment                                      │
│  • Entry/Exit Event Detection                              │
│  Output: {track_id: {face_id, bbox, event}}               │
└────────┬───────────────┬───────────────────────────────────┘
         │               │
         ▼               ▼
┌──────────────┐  ┌─────────────────┐
│  Database    │  │  Logging System │
│ (database.py)│  │   (logger.py)   │
│              │  │                 │
│ • Faces      │  │ • events.log    │
│ • Events     │  │ • Face Images   │
│ • Embeddings │  │ • Timestamps    │
└──────────────┘  └─────────────────┘
```

## Component Details

### 1. Main Application (main.py)

**Purpose**: Orchestrates all components

**Key Responsibilities**:

- Initialize all modules
- Video stream management
- Frame processing loop
- Coordinate detection → recognition → tracking
- Result visualization

**Data Flow**:

```
Frame → Detector → Recognizer → Tracker → Logger/DB → Display
```

### 2. Face Detector (detector.py)

**Technology**: YOLOv8 + OpenCV Haar Cascade

**Algorithm**:

1. Try YOLOv8 face detection first
2. If YOLOv8 fails or finds no faces → Haar Cascade fallback
3. Filter by confidence threshold
4. Return bounding boxes

**Output**: `[(x1, y1, x2, y2, confidence), ...]`

### 3. Face Recognizer (recognizer.py)

**Technology**: OpenCV-based (Custom Implementation)

**Why OpenCV Instead of InsightFace?**

- InsightFace requires C++ build tools (not available)
- OpenCV is more portable
- Demonstrates computer vision fundamentals

**Feature Extraction**:

1. **Histogram Features** (64 bins)
   - Captures intensity distribution
2. **Edge Features** (32 bins)
   - Sobel operators for edge detection
   - Captures structural information
3. **LBP Features** (32 bins)
   - Local Binary Pattern-inspired
   - Captures texture information

**Embedding Generation**:

```python
Features = [Histogram, Edges, LBP]
Embedding = Normalize(Concatenate(Features))
Embedding = Resize_to_128_dim(Embedding)
```

**Matching**:

- Cosine similarity between embeddings
- Threshold: 0.6 (configurable)

### 4. Face Tracker (tracker.py)

**Algorithm**: Centroid-based Tracking

**Components**:

**CentroidTracker**:

- Tracks objects using centroid positions
- Matches new detections to existing tracks
- Uses minimum distance matching

**Tracking Logic**:

```
1. Compute centroids: center = ((x1+x2)/2, (y1+y2)/2)
2. Build distance matrix between old and new centroids
3. Match using greedy algorithm (closest pairs first)
4. Register new objects (unmatched detections)
5. Deregister disappeared objects (timeout)
```

**Entry/Exit Detection**:

- **Entry**: New track_id appears
- **Exit**: track_id disappears for max_disappeared frames

### 5. Database (database.py)

**Technology**: SQLite + SQLAlchemy ORM

**Schema**:

```sql
-- Faces Table
CREATE TABLE faces (
    id INTEGER PRIMARY KEY,
    face_id VARCHAR(50) UNIQUE,
    embedding BLOB,           -- 128-dim numpy array as bytes
    first_seen DATETIME,
    last_seen DATETIME,
    total_appearances INTEGER
);

-- Events Table
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    face_id VARCHAR(50),
    event_type VARCHAR(10),   -- 'entry' or 'exit'
    timestamp DATETIME,
    image_path VARCHAR(255),
    confidence FLOAT
);
```

### 6. Logger (logger.py)

**Logging Strategy**:

1. **Console Logging**: Real-time events with emojis
2. **File Logging**: Detailed `events.log`
3. **Image Storage**: Timestamped face crops

**Directory Structure**:

```
logs/
├── events.log
└── entries/
    └── YYYY-MM-DD/
        └── FACE_XXXX_entry/exit_HH-MM-SS-mmmmmm.jpg
```

## Data Flow Diagram

```
Video Frame (1920x1080)
         ↓
    [Skip Logic]  ← config: skip_frames=2
         ↓
  Face Detection
    (YOLOv8 → Haar)
         ↓
  Bounding Boxes: [(x1,y1,x2,y2,conf), ...]
         ↓
   Crop Faces
         ↓
  Face Recognition
  (OpenCV Features)
         ↓
  Embeddings: [emb1, emb2, ...]
         ↓
    Match with DB ←→ Database (Known Faces)
         ↓
  Face IDs: ["FACE_0001", "FACE_0002", ...]
         ↓
  Centroid Tracking
         ↓
  Track Events: {track_id: {face_id, bbox, event}}
         ↓
    ┌────┴────┐
    ↓         ↓
Database    Logger
  Save      Save
 Events    Images
```

## Configuration System

**config.json** provides centralized control:

```json
{
  "detection": {
    "skip_frames": 2, // Process every Nth frame
    "confidence_threshold": 0.5 // Min detection confidence
  },
  "recognition": {
    "similarity_threshold": 0.6 // Min face match score
  },
  "tracking": {
    "max_disappeared": 30, // Frames before exit
    "max_distance": 50 // Max centroid distance (px)
  }
}
```

## Performance Characteristics

### Frame Processing Pipeline:

```
Total Time per Frame ≈ 40-60ms (CPU)
├── Detection: 20-30ms
├── Recognition: 15-25ms
└── Tracking: 2-5ms
```

### Expected FPS:

- **skip_frames=0**: 10-15 FPS
- **skip_frames=2**: 20-25 FPS (recommended)
- **skip_frames=5**: 25-30 FPS

### Memory Usage:

- Base: ~200MB
- With tracking: ~400-600MB
- Per face embedding: ~512 bytes

## Scalability Considerations

**Current System** (Single Video):

- Local processing
- SQLite database
- CPU-only inference

**Future Enhancements**:

- Multi-camera support
- GPU acceleration
- PostgreSQL for production
- Redis for caching
- Microservices architecture

## Error Handling

**Detection Failures**:

- YOLOv8 fails → Haar Cascade fallback
- No faces detected → Continue tracking

**Recognition Failures**:

- Embedding generation fails → Skip face
- No match found → Register new face

**Tracking Failures**:

- Track lost → Deregister after timeout
- Re-identification → Match by embedding

**Database Failures**:

- Transaction rollback
- Error logging
- Graceful degradation

## Security & Privacy

1. **Data Storage**: Local-only by default
2. **Embeddings**: Not reversible to images
3. **Identifiers**: Generic (FACE_XXXX)
4. **Access**: File system permissions

## Testing Strategy

1. **Unit Tests**: Test each module independently
2. **Integration Tests**: Test pipeline end-to-end
3. **Performance Tests**: Measure FPS and accuracy
4. **Edge Cases**: Occlusion, lighting, angles

---

**This architecture balances:**

- ✅ Simplicity (easy to understand)
- ✅ Modularity (easy to extend)
- ✅ Performance (real-time capable)
- ✅ Maintainability (clean code)
