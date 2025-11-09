"""
Database models for face tracking system
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()


class Face(Base):
    """Model for storing registered faces"""
    __tablename__ = 'faces'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    face_id = Column(String(50), unique=True, nullable=False)
    embedding = Column(LargeBinary, nullable=False)  # Stored as bytes
    first_seen = Column(DateTime, default=datetime.now)
    last_seen = Column(DateTime, default=datetime.now)
    total_appearances = Column(Integer, default=1)
    
    def __repr__(self):
        return f"<Face(id={self.id}, face_id={self.face_id}, first_seen={self.first_seen})>"


class Event(Base):
    """Model for storing entry/exit events"""
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    face_id = Column(String(50), nullable=False)
    event_type = Column(String(10), nullable=False)  # 'entry' or 'exit'
    timestamp = Column(DateTime, default=datetime.now)
    image_path = Column(String(255), nullable=False)
    confidence = Column(Float, default=1.0)
    
    def __repr__(self):
        return f"<Event(face_id={self.face_id}, type={self.event_type}, time={self.timestamp})>"


class DatabaseManager:
    """Manager class for database operations"""
    
    def __init__(self, db_path='face_tracker.db'):
        """Initialize database connection"""
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def add_face(self, face_id, embedding):
        """Add a new face to the database"""
        face = Face(
            face_id=face_id,
            embedding=embedding.tobytes()
        )
        self.session.add(face)
        self.session.commit()
        return face
    
    def get_face(self, face_id):
        """Retrieve a face by ID"""
        return self.session.query(Face).filter_by(face_id=face_id).first()
    
    def get_all_faces(self):
        """Retrieve all registered faces"""
        return self.session.query(Face).all()
    
    def update_face_last_seen(self, face_id):
        """Update the last seen timestamp for a face"""
        face = self.get_face(face_id)
        if face:
            face.last_seen = datetime.now()
            face.total_appearances += 1
            self.session.commit()
    
    def add_event(self, face_id, event_type, image_path, confidence=1.0):
        """Log an entry or exit event"""
        event = Event(
            face_id=face_id,
            event_type=event_type,
            image_path=image_path,
            confidence=confidence
        )
        self.session.add(event)
        self.session.commit()
        return event
    
    def get_unique_visitor_count(self):
        """Get the count of unique visitors"""
        return self.session.query(Face).count()
    
    def get_events_by_face(self, face_id):
        """Get all events for a specific face"""
        return self.session.query(Event).filter_by(face_id=face_id).all()
    
    def get_all_events(self):
        """Get all events"""
        return self.session.query(Event).all()
    
    def close(self):
        """Close database connection"""
        self.session.close()