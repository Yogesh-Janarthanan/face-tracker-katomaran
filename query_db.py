"""
Utility script to query database and view statistics
"""
import argparse
from database import DatabaseManager
from datetime import datetime
import numpy as np


def print_separator():
    print("=" * 70)


def show_statistics(db_path='face_tracker.db'):
    """Show overall statistics"""
    db = DatabaseManager(db_path)
    
    print_separator()
    print("FACE TRACKING STATISTICS")
    print_separator()
    
    # Unique visitors
    unique_count = db.get_unique_visitor_count()
    print(f"\n📊 Total Unique Visitors: {unique_count}")
    
    # All faces
    faces = db.get_all_faces()
    print(f"\n👥 Registered Faces:")
    for face in faces:
        print(f"  • {face.face_id}")
        print(f"    - First seen: {face.first_seen}")
        print(f"    - Last seen: {face.last_seen}")
        print(f"    - Total appearances: {face.total_appearances}")
        print()
    
    # Events summary
    events = db.get_all_events()
    entry_count = sum(1 for e in events if e.event_type == 'entry')
    exit_count = sum(1 for e in events if e.event_type == 'exit')
    
    print(f"\n📝 Events Summary:")
    print(f"  • Total events: {len(events)}")
    print(f"  • Entries: {entry_count}")
    print(f"  • Exits: {exit_count}")
    
    db.close()
    print_separator()


def show_events(db_path='face_tracker.db', limit=20):
    """Show recent events"""
    db = DatabaseManager(db_path)
    
    events = db.get_all_events()
    events = sorted(events, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    print_separator()
    print(f"RECENT EVENTS (Last {limit})")
    print_separator()
    
    for event in events:
        icon = "🔵" if event.event_type == "entry" else "🔴"
        print(f"\n{icon} {event.event_type.upper()}")
        print(f"  Face ID: {event.face_id}")
        print(f"  Time: {event.timestamp}")
        print(f"  Confidence: {event.confidence:.3f}")
        print(f"  Image: {event.image_path}")
    
    db.close()
    print_separator()


def show_face_details(face_id, db_path='face_tracker.db'):
    """Show details for a specific face"""
    db = DatabaseManager(db_path)
    
    face = db.get_face(face_id)
    
    if not face:
        print(f"Face {face_id} not found in database")
        return
    
    print_separator()
    print(f"DETAILS FOR {face_id}")
    print_separator()
    
    print(f"\n📋 Face Information:")
    print(f"  • ID: {face.face_id}")
    print(f"  • First seen: {face.first_seen}")
    print(f"  • Last seen: {face.last_seen}")
    print(f"  • Total appearances: {face.total_appearances}")
    
    # Get events for this face
    events = db.get_events_by_face(face_id)
    
    print(f"\n📝 Events ({len(events)} total):")
    for event in sorted(events, key=lambda x: x.timestamp):
        icon = "🔵" if event.event_type == "entry" else "🔴"
        print(f"  {icon} {event.event_type.upper()} at {event.timestamp}")
    
    db.close()
    print_separator()


def export_to_csv(db_path='face_tracker.db', output_file='export.csv'):
    """Export data to CSV"""
    import csv
    
    db = DatabaseManager(db_path)
    events = db.get_all_events()
    
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Face ID', 'Event Type', 'Timestamp', 'Confidence', 'Image Path'])
        
        for event in events:
            writer.writerow([
                event.face_id,
                event.event_type,
                event.timestamp,
                event.confidence,
                event.image_path
            ])
    
    db.close()
    print(f"✓ Exported {len(events)} events to {output_file}")


def main():
    parser = argparse.ArgumentParser(description='Face Tracker Database Utility')
    parser.add_argument(
        '--db',
        type=str,
        default='face_tracker.db',
        help='Path to database file'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Stats command
    subparsers.add_parser('stats', help='Show overall statistics')
    
    # Events command
    events_parser = subparsers.add_parser('events', help='Show recent events')
    events_parser.add_argument(
        '--limit',
        type=int,
        default=20,
        help='Number of events to show'
    )
    
    # Face command
    face_parser = subparsers.add_parser('face', help='Show details for specific face')
    face_parser.add_argument('face_id', type=str, help='Face ID to query')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export data to CSV')
    export_parser.add_argument(
        '--output',
        type=str,
        default='export.csv',
        help='Output CSV file'
    )
    
    args = parser.parse_args()
    
    if args.command == 'stats':
        show_statistics(args.db)
    elif args.command == 'events':
        show_events(args.db, args.limit)
    elif args.command == 'face':
        show_face_details(args.face_id, args.db)
    elif args.command == 'export':
        export_to_csv(args.db, args.output)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()      