# VS Code Setup Guide for Face Tracker Project

This guide will walk you through setting up the Face Tracker project in VS Code from scratch.

## Prerequisites

Before you begin, ensure you have:

- ✅ Python 3.8 or higher installed
- ✅ VS Code installed
- ✅ Git (optional, for version control)

## Step-by-Step Setup in VS Code

### 1. Install Python Extension

1. Open VS Code
2. Click on the Extensions icon (or press `Ctrl+Shift+X` / `Cmd+Shift+X`)
3. Search for "Python"
4. Install the official Python extension by Microsoft
5. Restart VS Code if prompted

### 2. Create Project Folder

**Option A: Using VS Code**

1. Open VS Code
2. Click `File` → `Open Folder`
3. Create a new folder named `face_tracker`
4. Select the folder

**Option B: Using Terminal**

```bash
mkdir face_tracker
cd face_tracker
code .
```

### 3. Copy Project Files

1. Copy all the project files into your `face_tracker` folder:

   - `main.py`
   - `detector.py`
   - `recognizer.py`
   - `tracker.py`
   - `database.py`
   - `logger.py`
   - `config.json`
   - `requirements.txt`
   - `README.md`
   - `query_db.py`
   - `.gitignore`
   - `setup.sh` (for Mac/Linux)
   - `setup.bat` (for Windows)

2. Your folder structure should look like:

```
face_tracker/
├── main.py
├── detector.py
├── recognizer.py
├── tracker.py
├── database.py
├── logger.py
├── config.json
├── requirements.txt
├── README.md
├── query_db.py
├── .gitignore
├── setup.sh
└── setup.bat
```

### 4. Create Virtual Environment

**Method 1: Using VS Code Terminal**

1. Open terminal in VS Code: `Terminal` → `New Terminal` (or `` Ctrl+` ``)

2. Create virtual environment:

**On Windows:**

```bash
python -m venv venv
```

**On Mac/Linux:**

```bash
python3 -m venv venv
```

**Method 2: Using Command Palette**

1. Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
2. Type "Python: Create Environment"
3. Select "Venv"
4. Choose your Python interpreter
5. Select `requirements.txt` when prompted

### 5. Activate Virtual Environment

**On Windows:**

```bash
venv\Scripts\activate
```

**On Mac/Linux:**

```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

**VS Code Auto-Selection:**

1. Press `Ctrl+Shift+P` / `Cmd+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose the interpreter from `./venv/...`

### 6. Install Dependencies

With the virtual environment activated:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:

- opencv-python
- numpy
- Pillow
- ultralytics (YOLOv8)
- insightface
- onnxruntime
- filterpy
- sqlalchemy
- python-dotenv

**Note:** Installation may take 5-10 minutes, especially for InsightFace.

### 7. Download Test Video

1. Go to: https://drive.google.com/drive/folders/15YCN3CYb97GyIoNUV6NJxGNIfrUBFUJ
2. Download the video file
3. Save it as `video.mp4` in your project folder

Or update `config.json`:

```json
{
  "video": {
    "source": "path/to/your/video.mp4",
    ...
  }
}
```

### 8. Configure VS Code Settings (Optional)

Create `.vscode/settings.json` in your project:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "autopep8",
  "python.analysis.typeCheckingMode": "basic",
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    "*.db": false,
    "logs/": false
  }
}
```

### 9. Run the Project

**Method 1: Using Terminal**

```bash
python main.py
```

**Method 2: Using VS Code Debugger**

1. Open `main.py`
2. Press `F5` or click `Run` → `Start Debugging`
3. Select "Python File"

**Method 3: Create Launch Configuration**

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Face Tracker",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal",
      "justMyCode": true
    },
    {
      "name": "Python: Face Tracker (Custom Video)",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal",
      "args": ["--video", "path/to/video.mp4"],
      "justMyCode": true
    },
    {
      "name": "Python: Query Database",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/query_db.py",
      "console": "integratedTerminal",
      "args": ["stats"],
      "justMyCode": true
    }
  ]
}
```

### 10. Monitor Execution

**Terminal Output:**

- Real-time face detection events
- Entry/exit notifications
- Processing statistics

**Log Files:**

- `logs/events.log` - Detailed event log
- `logs/entries/YYYY-MM-DD/` - Saved face images

**Database:**

- `face_tracker.db` - SQLite database with all data

### 11. Query Results

**Using Terminal:**

```bash
# Show statistics
python query_db.py stats

# Show recent events
python query_db.py events --limit 20

# Show specific face details
python query_db.py face FACE_0001

# Export to CSV
python query_db.py export --output results.csv
```

**Using Python Script:**

```python
from database import DatabaseManager

db = DatabaseManager('face_tracker.db')
print(f"Unique visitors: {db.get_unique_visitor_count()}")
```

**Using SQLite Extension in VS Code:**

1. Install "SQLite" extension
2. Right-click `face_tracker.db`
3. Select "Open Database"
4. Explore tables in the SQLITE EXPLORER

## Useful VS Code Shortcuts

| Action          | Windows/Linux                      | Mac                               |
| --------------- | ---------------------------------- | --------------------------------- |
| Open Terminal   | `` Ctrl+` ``                       | `` Cmd+` ``                       |
| Run File        | `Ctrl+Shift+P` → "Run Python File" | `Cmd+Shift+P` → "Run Python File" |
| Debug           | `F5`                               | `F5`                              |
| Stop Debugging  | `Shift+F5`                         | `Shift+F5`                        |
| Command Palette | `Ctrl+Shift+P`                     | `Cmd+Shift+P`                     |
| Toggle Sidebar  | `Ctrl+B`                           | `Cmd+B`                           |

## Troubleshooting in VS Code

### Issue: Wrong Python Interpreter

**Solution:**

1. Press `Ctrl+Shift+P` / `Cmd+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose the one from your `venv` folder

### Issue: Import Errors

**Solution:**

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall packages
pip install -r requirements.txt
```

### Issue: Terminal Not Using Virtual Environment

**Solution:**

1. Close all terminals in VS Code
2. Open new terminal
3. Virtual environment should activate automatically
4. If not, activate manually (see Step 5)

### Issue: Cannot See Output Window

**Solution:**

- Make sure `"show_video": true` in `config.json`
- OpenCV window may appear behind VS Code
- Check taskbar/dock for the window

## Running with Different Configurations

### Custom Video File

```bash
python main.py --video test_video.mp4
```

### RTSP Stream

```bash
python main.py --video rtsp://192.168.1.100:554/stream
```

### Custom Config File

```bash
python main.py --config my_config.json
```

## Next Steps

1. ✅ Run the system on the test video
2. ✅ Check `logs/events.log` for events
3. ✅ View saved face images in `logs/entries/`
4. ✅ Query database using `query_db.py`
5. ✅ Test with RTSP stream (if available)
6. ✅ Create demo video showing your implementation
7. ✅ Push to GitHub
8. ✅ Submit before deadline

## Tips for Development

1. **Use Breakpoints**: Click left of line numbers to set breakpoints
2. **Use Debug Console**: Test expressions while debugging
3. **Watch Variables**: Add variables to the Watch panel
4. **Use Terminal**: Quick testing with Python REPL (`python`)
5. **Split Editor**: View multiple files side-by-side

## Project Structure in VS Code

```
face_tracker/
├── 📁 .vscode/              # VS Code settings (optional)
│   ├── settings.json
│   └── launch.json
├── 📁 venv/                 # Virtual environment
├── 📁 logs/                 # Generated logs
│   ├── events.log
│   └── 📁 entries/
├── 📄 main.py               # Main application
├── 📄 detector.py           # Face detection
├── 📄 recognizer.py         # Face recognition
├── 📄 tracker.py            # Face tracking
├── 📄 database.py           # Database management
├── 📄 logger.py             # Logging utilities
├── 📄 query_db.py           # Database query tool
├── 📄 config.json           # Configuration
├── 📄 requirements.txt      # Dependencies
├── 📄 README.md             # Documentation
├── 📄 .gitignore           # Git ignore rules
├── 📄 face_tracker.db      # SQLite database
└── 📄 video.mp4            # Test video
```

## Recommended VS Code Extensions

1. **Python** (Microsoft) - Essential
2. **Pylance** (Microsoft) - Language support
3. **SQLite** (alexcvzz) - Database viewing
4. **GitLens** (Eric Amodio) - Git integration
5. **Better Comments** (Aaron Bond) - Comment highlighting
6. **Error Lens** (Alexander) - Inline error display

---

Happy Coding! 🚀
