# Trash Transform

## 🔍 Description
Trash Transform is an automated waste sorting system using YOLOv8 integrated with RFID, ESP32, and Firebase for a reward points system. This intelligent waste management solution helps promote environmental consciousness through technology and gamification.

## 🏗️ System Architecture

### Main Components:
- **FastAPI Web Server** (`app.py`) - HTTP API for image uploads and processing
- **Socket Server** (`server_2.py`) - Real-time communication with ESP32 devices
- **Frontend** (`index.html` + `script.js`) - Web interface for image uploads
- **YOLOv8 Model** (`best.pt`) - Computer vision model for object detection
- **Firebase Integration** - Database and reward point management system
- **ESP32 Devices** - Hardware controllers with RFID readers and OLED displays

## 🚀 Installation

### Prerequisites
```bash
pip install fastapi uvicorn ultralytics opencv-python pillow firebase-admin python-dotenv
```

### Environment Variables Setup
1. Copy `.env.example` to `.env`
2. Configure the following values:

```env
# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=5000

# ESP32 Configuration  
ESP_HOST=192.168.1.100
ESP_PORT=5001

# YOLO Configuration
YOLO_MODEL_PATH=best.pt
YOLO_CONFIDENCE_THRESHOLD=0.8
```

### Firebase Setup
1. Download `serviceAccountKey.json` from Firebase Console
2. Place the file in the root directory

## 🔧 Running the Application

### 1. FastAPI Web Server
```bash
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Socket Server (for ESP32)
```bash
python server_2.py
```

### 3. Web Interface
Open `index.html` in your browser or serve with a web server:
```bash
python -m http.server 3000
```

## 📡 API Endpoints

### POST /detect/
Upload image for object detection

**Request:**
- `file`: Image file (JPEG/PNG, max 10MB)

**Response:**
```json
{
  "detections": [
    {
      "class": "object_name",
      "confidence": 0.95,
      "bbox": [x1, y1, x2, y2]
    }
  ],
  "total_objects": 1
}
```

## ⚙️ Environment Variables Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `SERVER_HOST` | `0.0.0.0` | Socket server host |
| `SERVER_PORT` | `5000` | Socket server port |
| `ESP_HOST` | `192.168.137.157` | ESP32 IP address |
| `ESP_PORT` | `5001` | ESP32 port |
| `YOLO_MODEL_PATH` | `best.pt` | YOLO model file path |
| `YOLO_CONFIDENCE_THRESHOLD` | `0.8` | Detection confidence threshold |
| `WEBCAM_INDEX` | `1` | Webcam device index |
| `DETECTION_TIMEOUT` | `15` | Detection timeout (seconds) |

## 🛠️ Troubleshooting

### Model Loading Error
```
Error loading YOLO model: [Errno 2] No such file or directory: 'best.pt'
```
**Solution:** Ensure the `best.pt` file exists in the correct directory

### Firebase Error
```
Error initializing Firebase: could not load serviceAccountKey.json
```
**Solution:** Download and place `serviceAccountKey.json` in the root directory

### Webcam Error
```
Error: Cannot open webcam
```
**Solution:** 
- Ensure webcam is connected
- Try changing `WEBCAM_INDEX` in environment variables
- Check webcam permissions

### ESP32 Connection Error
```
Error sending data to ESP: [Errno 111] Connection refused
```
**Solution:**
- Check ESP32 IP address and port
- Ensure ESP32 is on the same network
- Update `ESP_HOST` and `ESP_PORT` in environment variables

## 🔐 Security Notes

1. **CORS Configuration**: In production, replace `allow_origins=["*"]` with specific domains
2. **File Upload**: File size and type validation is implemented
3. **Environment Variables**: Never commit `.env` files to version control

## � Development

### Adding New Detection Classes
1. Retrain YOLO model with new classes
2. Replace `best.pt` file
3. Update Firebase point system if needed

### Debugging
- Use `--reload` flag for development
- Check terminal logs for error messages
- Test API with Postman or curl

### Code Structure
- `app.py` - Main FastAPI application
- `server_2.py` - Socket server for ESP32 communication
- `script.js` - Frontend JavaScript for image upload
- `*.ino` - Arduino code for ESP32 devices

## 📊 Monitoring

The server displays logs for:
- Incoming RFID connections
- Object detection results  
- ESP32 data transmission status
- Error handling and debugging

## 🌟 Features

- **Real-time Object Detection**: YOLOv8-powered computer vision for waste classification
- **RFID Integration**: User identification and tracking system
- **Reward System**: Points-based gamification through Firebase to encourage proper waste sorting
- **Multi-device Support**: Multiple ESP32 controllers for scalable deployment
- **Web Interface**: User-friendly upload interface for manual detection
- **Live Monitoring**: Real-time status updates via OLED displays