@'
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

- **Python 3.9 – 3.11** (3.12+ may not have MediaPipe wheels yet)
- Webcam
- Windows 10/11 (tested), macOS/Linux should work with minor tweaks

---

## 🛠️ Setup

### 1. Clone the repo
```bash
git clone https://github.com/ShehryarRaza09/gesture-laptop.git
cd gesture-laptop