"""
Installation Verification Script
Tests if all dependencies are properly installed
"""
import sys
import subprocess

def test_import(module_name, display_name=None):
    """Test if a module can be imported"""
    if display_name is None:
        display_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {display_name}")
        return True
    except ImportError as e:
        print(f"✗ {display_name} - {str(e)}")
        return False

def test_python_version():
    """Check Python version"""
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major == 3 and version.minor >= 8:
        print(f"✓ Python {version_str} (Compatible)")
        return True
    else:
        print(f"✗ Python {version_str} (Need 3.8+)")
        return False

def test_opencv():
    """Test OpenCV with video capabilities"""
    try:
        import cv2
        print(f"✓ OpenCV {cv2.__version__}")
        return True
    except ImportError:
        print("✗ OpenCV")
        return False

def test_insightface():
    """Test InsightFace"""
    try:
        import insightface
        from insightface.app import FaceAnalysis
        print("✓ InsightFace")
        return True
    except ImportError as e:
        print(f"✗ InsightFace - {str(e)}")
        return False

def test_yolo():
    """Test YOLO/Ultralytics"""
    try:
        from ultralytics import YOLO
        print("✓ Ultralytics (YOLOv8)")
        return True
    except ImportError as e:
        print(f"✗ Ultralytics - {str(e)}")
        return False

def test_database():
    """Test database creation"""
    try:
        from database import DatabaseManager
        import os
        
        # Create test database
        test_db = "test_verify.db"
        db = DatabaseManager(test_db)
        db.close()
        
        # Clean up
        if os.path.exists(test_db):
            os.remove(test_db)
        
        print("✓ Database Module")
        return True
    except Exception as e:
        print(f"✗ Database Module - {str(e)}")
        return False

def test_config():
    """Test config file exists"""
    import os
    import json
    
    try:
        if os.path.exists('config.json'):
            with open('config.json', 'r') as f:
                config = json.load(f)
            print("✓ Configuration File")
            return True
        else:
            print("✗ Configuration File (config.json not found)")
            return False
    except Exception as e:
        print(f"✗ Configuration File - {str(e)}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Face Tracker - Installation Verification")
    print("=" * 60)
    print()
    
    print("Testing Python...")
    print("-" * 60)
    results = []
    results.append(test_python_version())
    print()
    
    print("Testing Core Dependencies...")
    print("-" * 60)
    results.append(test_import('numpy', 'NumPy'))
    results.append(test_import('PIL', 'Pillow'))
    results.append(test_opencv())
    print()
    
    print("Testing AI/ML Libraries...")
    print("-" * 60)
    results.append(test_yolo())
    results.append(test_insightface())
    results.append(test_import('onnxruntime', 'ONNX Runtime'))
    print()
    
    print("Testing Utilities...")
    print("-" * 60)
    results.append(test_import('sqlalchemy', 'SQLAlchemy'))
    results.append(test_import('filterpy', 'FilterPy'))
    print()
    
    print("Testing Project Modules...")
    print("-" * 60)
    results.append(test_config())
    results.append(test_database())
    results.append(test_import('detector', 'Face Detector'))
    results.append(test_import('recognizer', 'Face Recognizer'))
    results.append(test_import('tracker', 'Face Tracker'))
    results.append(test_import('logger', 'Log Manager'))
    print()
    
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"🎉 All tests passed! ({passed}/{total})")
        print("✓ System is ready to use!")
        print()
        print("Next steps:")
        print("1. Download test video and save as 'video.mp4'")
        print("2. Run: python main.py")
    else:
        print(f"⚠️  Some tests failed ({passed}/{total})")
        print()
        print("Please install missing dependencies:")
        print("pip install -r requirements.txt")
    
    print("=" * 60)

if __name__ == '__main__':
    main()