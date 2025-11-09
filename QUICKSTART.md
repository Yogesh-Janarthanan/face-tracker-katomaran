# Quick Start Guide

Get up and running in 5 minutes!

## 🚀 Quick Setup

### Windows

```bash
# 1. Open PowerShell/CMD in project folder
# 2. Run setup script
setup.bat

# 3. Download video and save as video.mp4
# 4. Run the system
python main.py
```

### Mac/Linux

```bash
# 1. Open Terminal in project folder
# 2. Run setup script
chmod +x setup.sh
./setup.sh

# 3. Activate environment
source venv/bin/activate

# 4. Download video and save as video.mp4
# 5. Run the system
python main.py
```

## 📋 What Gets Installed

- YOLOv8 for face detection
- InsightFace for face recognition
- OpenCV for video processing
- SQLite for data storage
- All necessary Python packages

## 🎮 Basic Commands

```bash
# Run with default video
python main.py

# Run with custom video
python main.py --video my_video.mp4

# Run with RTSP stream
python main.py --video rtsp://camera-ip:port/stream

# View statistics
python query_db.py stats

# View recent events
python query_db.py events

# Export data
python query_db.py export
```

## 📊 Check Results

After running:

1. **Console**: See real-time tracking updates
2. **Video Window**: Watch faces being tracked (press 'q' to quit)
3. **Logs**: Check `logs/events.log`
4. **Images**: See faces in `logs/entries/YYYY-MM-DD/`
5. **Database**: Query `face_tracker.db`

## ⚙️ Quick Configuration

Edit `config.json` to change:

```json
{
  "detection": {
    "skip_frames": 2, // Process every 3rd frame (0=every frame)
    "confidence_threshold": 0.5 // Detection confidence (0-1)
  },
  "recognition": {
    "similarity_threshold": 0.4 // Face matching threshold (0-1)
  },
  "display": {
    "show_video": true // Show live video window
  }
}
```

## 🔧 Common Issues

**Issue**: Dependencies fail to install  
**Fix**: Make sure Python 3.8+ is installed and try again

**Issue**: Video not found  
**Fix**: Update `config.json` with correct video path

**Issue**: Slow performance  
**Fix**: Increase `skip_frames` value in config (try 3 or 5)

**Issue**: No window appears  
**Fix**: Set `"show_video": true` in config.json

## 📞 Need Help?

1. Check `README.md` for detailed documentation
2. Check `VSCODE_SETUP.md` for VS Code setup
3. Check log files: `logs/events.log`

## 🎯 Expected Output

```
Loaded InsightFace model: buffalo_l
Loaded 0 known faces from database
Starting face tracking on: video.mp4
Video: 1920x1080 @ 30 FPS

🔵 EVENT: ENTRY | Face ID: FACE_0001 | Time: 2025-11-08 10:15:23
✨ NEW FACE REGISTERED | Face ID: FACE_0001
🔵 EVENT: ENTRY | Face ID: FACE_0002 | Time: 2025-11-08 10:15:27
✨ NEW FACE REGISTERED | Face ID: FACE_0002
🔴 EVENT: EXIT | Face ID: FACE_0001 | Time: 2025-11-08 10:16:15

Processed 100 frames | FPS: 24.5 | Unique visitors: 2
```

## ✅ Checklist

- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Test video downloaded
- [ ] Can run `python main.py`
- [ ] Video window appears
- [ ] Faces are being detected
- [ ] Logs are being created
- [ ] Database is populated

## 🎬 Demo Video Required

Remember to create a Loom/YouTube video showing:

1. Your code structure
2. Running the system
3. Results (logs, images, database)
4. Explanation of your approach

**Without video, submission will not be reviewed!**

---

For detailed instructions, see `README.md`  
For VS Code setup, see `VSCODE_SETUP.md`
