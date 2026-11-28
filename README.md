# 🎥 Voice-Controlled Object Detection & Tracking

A real-time computer vision application that detects and tracks objects in a video using **YOLOv8-World**,
controlled through a **Tkinter GUI**, **Turkish voice commands** or typed commands.
It can also detect **running people** based on their movement between frames.

## ✨ Features
- **Object detection** with the open-vocabulary YOLOv8-World model (person, car, basketball)
- **Object tracking** with persistent IDs (ByteTrack / BoT-SORT via Ultralytics)
- **Running detection:** flags people whose position changes faster than a threshold between frames
- **Shape selection:** mark objects with a square or a circle
- **Three ways to control:**
  - GUI buttons (target, shape, action)
  - Voice commands in Turkish (Google Speech Recognition)
  - Typed commands in the terminal (fallback when no microphone / internet)

## 🗣️ Example Commands
| Command | Action |
|---------|--------|
| `insanı bul` | Detect people |
| `arabayı takip et` | Track cars |
| `topu bul` | Detect the basketball |
| `koşanları bul` | Highlight running people |
| `daire çiz` / `kare çiz` | Change the marker shape |
| `takibi durdur` | Stop processing |

## 🛠️ Tech Stack
Python · Ultralytics YOLOv8-World · OpenCV · Tkinter · Pillow · SpeechRecognition · PyAudio

## 🚀 How to Run
```bash
git clone https://github.com/CananMutlu/Voice-Controlled-Object-Tracking.git
cd Voice-Controlled-Object-Tracking

python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

python download_video.py       # downloads the sample video (sample_video.mp4)
python main.py
```
- The YOLOv8-World model (`yolov8s-world.pt`) is downloaded automatically on the first run.
- Voice commands need a microphone and an internet connection; otherwise type commands in the terminal.

## 📁 Project Structure
```
├── main.py                     # GUI, video loop, detection / tracking / running detection
├── voice_command.py            # Voice + text command processor (runs in background threads)
├── download_video.py           # Downloads the sample video
├── generate_report.py          # Generates the project report (.docx)
├── Proje_Raporu.docx           # Project report (Turkish)
├── Proje_Raporu_Detayli.docx   # Detailed project report (Turkish)
└── requirements.txt
```

## 🎬 Sample Video
The sample video is [people-detection.mp4](https://github.com/intel-iot-devkit/sample-videos) from Intel's IoT DevKit sample videos.
