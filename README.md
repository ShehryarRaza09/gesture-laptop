# 🖐️ Gesture-Controlled Laptop

Control your entire laptop with hand gestures via webcam — no mouse, no keyboard.

Built with **Python**, **MediaPipe Hands**, **OpenCV**, and **PyAutoGUI**.

---

## ✨ Features

- **Two-hand control** — one hand moves cursor, the other clicks
- **System-wide** — works in Chrome, File Explorer, VS Code, any app
- **Full mouse** — move, click, double-click, right-click, drag, scroll
- **Media controls** — play/pause, volume up/down
- **Smooth cursor** — One Euro Filter for jitter-free movement
- **High performance** — 25-40 FPS with threading + VIDEO inference mode
- **Fist-hold** — press and hold left button for drag-select

---

## 🎮 Gesture Cheat Sheet

### 🖐️ RIGHT Hand — Cursor & Volume
| Gesture | Action |
|---------|--------|
| ☝️ Index only | Move cursor |
| ✌️ Two fingers — lift & hold | Scroll up |
| ✌️ Two fingers — lower & hold | Scroll down |
| 👍 Thumbs up | Volume up |
| 👎 Thumbs down | Volume down |

### ✋ LEFT Hand — Clicks & Actions
| Gesture | Action |
|---------|--------|
| 👌 OK sign | Single click |
| 👌 → 👌 fast | Double click |
| ✊ Fist (hold) | Hold left button (drag-select) |
| 🤏 Pinch | Drag |
| 🤙 Pinky only | Right-click / context menu |
| 🖐️ Open palm | Play/Pause |

---

## 📦 Requirements

- **Python 3.9 – 3.12**
- Webcam
- Windows 10/11 (tested), macOS/Linux should work with minor tweaks

---

## 🛠️ Setup

### 1. Clone the repo
```bash
git clone https://github.com/ShehryarRaza09/gesture-laptop.git
cd gesture-laptop
```

### 2. Create a virtual environment and install dependencies
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Get the hand-landmark model
The app needs MediaPipe's `hand_landmarker.task` model next to `main.py`.
It is downloaded automatically on first run. To fetch it manually:
```bash
curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

### 4. Run
```bash
python main.py
```
Press **Esc** in the preview window to quit.

---

## ⚙️ Configuration

All tunables (camera index, resolution, smoothing, gesture timings, scroll speed, preview size)
live in [`config.py`](config.py).

## 📁 Project Structure

| File | Purpose |
|------|---------|
| `main.py` | Capture thread, hand tracking and the gesture → action loop |
| `gestures.py` | Finger-state detection and gesture classification |
| `controller.py` | All mouse / keyboard side effects (PyAutoGUI) |
| `filters.py`, `one_euro_filter.py` | Cursor smoothing |
| `utils.py` | FPS counter, distance, logging |
| `config.py` | Settings |

## 📄 License

MIT — see [LICENSE](LICENSE).
