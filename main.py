"""Gesture-controlled laptop — FINAL with fist-hold.

LEFT hand  : OK = click (double OK = double-click), FIST = hold left button,
             pinch = drag, pinky = right-click, palm = play/pause
RIGHT hand : index = move cursor, 2 fingers = SCROLL (joystick),
             thumb = volume
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["GLOG_minloglevel"] = "3"
os.environ.setdefault("OMP_NUM_THREADS", "4")

import threading
import queue
import time
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import pyautogui

import config
from utils import FPSCounter, log, distance
from filters import CursorFilter
from gestures import classify, GestureStabilizer, fingers_up
from controller import Controller

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

HAND_CONNECTIONS = (
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),
    (13,17),(17,18),(18,19),(19,20),
    (0,17)
)

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")

frame_q = queue.Queue(maxsize=1)
stop_flag = threading.Event()
frame_counter = 0


def capture_loop():
    cap = cv2.VideoCapture(config.CAM_INDEX, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, config.TARGET_FPS)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    try:
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    except Exception:
        pass
    while not stop_flag.is_set():
        ok, frame = cap.read()
        if not ok:
            time.sleep(0.01)
            continue
        frame = cv2.flip(frame, 1)
        if not frame_q.empty():
            try:
                frame_q.get_nowait()
            except queue.Empty:
                pass
        frame_q.put(frame)
    cap.release()


MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/latest/hand_landmarker.task")


def ensure_model():
    """Download the MediaPipe hand-landmark model on first run."""
    if os.path.exists(MODEL_PATH):
        return True
    print(f"[INFO] Downloading hand landmark model to {MODEL_PATH} ...")
    try:
        import urllib.request
        tmp = MODEL_PATH + ".part"
        urllib.request.urlretrieve(MODEL_URL, tmp)
        os.replace(tmp, MODEL_PATH)
        return True
    except Exception as e:
        print(f"[ERROR] Could not download the model ({e}).")
        print(f"        Download it manually from {MODEL_URL}")
        print(f"        and save it as {MODEL_PATH}")
        return False


def map_to_screen(x, y, x_lo, x_hi, y_lo, y_hi, sw, sh):
    x = max(min(x, x_hi), x_lo)
    y = max(min(y, y_hi), y_lo)
    nx = np.interp(x, (x_lo, x_hi), (0, sw))
    ny = np.interp(y, (y_lo, y_hi), (0, sh))
    return nx, ny


def main():
    global frame_counter
    log("Session start")

    if not ensure_model():
        return

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=VisionRunningMode.VIDEO,
        num_hands=config.MAX_HANDS,
        min_hand_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_hand_presence_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
    )
    landmarker = HandLandmarker.create_from_options(options)

    screen_w, screen_h = pyautogui.size()
    ctrl = Controller(screen_w, screen_h)
    cursor_filter = CursorFilter()

    click_stab = GestureStabilizer(config.CLICK_STABLE_FRAMES)
    drag_stab = GestureStabilizer(config.DRAG_HOLD_FRAMES)
    right_stab = GestureStabilizer(3)
    palm_stab = GestureStabilizer(3)
    thumb_stab = GestureStabilizer(config.VOLUME_STABLE_FRAMES)

    scroll_track = {}
    fps_counter = FPSCounter()

    t = threading.Thread(target=capture_loop, daemon=True)
    t.start()

    fw, fh = config.FRAME_WIDTH, config.FRAME_HEIGHT
    x_lo, x_hi = config.FRAME_REDUCTION, fw - config.FRAME_REDUCTION
    y_lo, y_hi = config.FRAME_REDUCTION, fh - config.FRAME_REDUCTION
    sq = config.INFER_SIZE

    small_buf = np.empty((sq, sq, 3), dtype=np.uint8)
    rw, rh = config.RENDER_WIDTH, config.RENDER_HEIGHT

    if config.SHOW_PREVIEW:
        # Resizable preview (keeps aspect ratio); starts at PREVIEW_WIDTH x PREVIEW_HEIGHT
        cv2.namedWindow("Gesture Laptop Control",
                        cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow("Gesture Laptop Control",
                         config.PREVIEW_WIDTH, config.PREVIEW_HEIGHT)

    last_seen = {
        "Left":  {"frame": -999, "pts": None},
        "Right": {"frame": -999, "pts": None},
    }

    video_start = time.time()

    while True:
        try:
            frame = frame_q.get(timeout=1.0)
        except queue.Empty:
            # No frame yet (camera starting or unavailable) - keep the UI responsive
            if cv2.waitKey(1) & 0xFF == 27:
                break
            continue
        frame_counter += 1
        fps = fps_counter.update()

        # ---------- 16:10 render canvas ----------
        target_ar = rw / rh
        src_ar = fw / fh
        if src_ar > target_ar:
            new_w = int(fh * target_ar)
            cx = (fw - new_w) // 2
            crop = frame[0:fh, cx:cx + new_w]
            crop_x0, crop_y0, crop_w, crop_h = cx, 0, new_w, fh
        else:
            new_h = int(fw / target_ar)
            cy = (fh - new_h) // 2
            crop = frame[cy:cy + new_h, 0:fw]
            crop_x0, crop_y0, crop_w, crop_h = 0, cy, fw, new_h

        canvas = cv2.resize(crop, (rw, rh), interpolation=cv2.INTER_AREA)

        # ---------- Square crop for MediaPipe ----------
        side = min(fh, fw)
        x0 = (fw - side) // 2
        y0 = (fh - side) // 2
        square = frame[y0:y0 + side, x0:x0 + side]
        cv2.resize(square, (sq, sq), dst=small_buf, interpolation=cv2.INTER_LINEAR)

        rgb = cv2.cvtColor(small_buf, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        ts_ms = int((time.time() - video_start) * 1000)
        result = landmarker.detect_for_video(mp_image, ts_ms)

        # ---------- Parse hands ----------
        hands_data = []
        if result.hand_landmarks:
            for i, hand_lms in enumerate(result.hand_landmarks):
                if i < len(result.handedness):
                    raw_label = result.handedness[i][0].display_name or "Right"
                else:
                    raw_label = "Right"

                hand_label = "Left" if raw_label == "Right" else "Right"

                lm_list = [(int(lm.x * side + x0), int(lm.y * side + y0)) for lm in hand_lms]
                gesture = classify(lm_list, hand_label)

                if gesture == "THUMB":
                    gesture = "THUMB_DOWN" if lm_list[4][1] > lm_list[3][1] else "THUMB_UP"

                hands_data.append({"label": hand_label, "lm": lm_list, "gesture": gesture})

                last_seen[hand_label]["frame"] = frame_counter
                last_seen[hand_label]["pts"] = lm_list

        # ---------- Skeleton ----------
        if config.DRAW_LANDMARKS:
            sx = rw / crop_w
            sy = rh / crop_h
            for label in ("Left", "Right"):
                pts = last_seen[label]["pts"]
                if pts is None:
                    continue
                age = frame_counter - last_seen[label]["frame"]
                if age > config.HAND_GRACE_FRAMES:
                    continue
                alpha = 1.0 - (age / max(1, config.HAND_GRACE_FRAMES))
                base = (255, 128, 0) if label == "Right" else (0, 255, 0)
                color = tuple(int(c * alpha) for c in base)
                cpts = [(int((p[0] - crop_x0) * sx), int((p[1] - crop_y0) * sy)) for p in pts]
                for a, b in HAND_CONNECTIONS:
                    cv2.line(canvas, cpts[a], cpts[b], color, 2)
                for p in cpts:
                    cv2.circle(canvas, p, 4, (255, 0, 255), -1)

        left_hand = next((h for h in hands_data if h["label"] == "Left"), None)
        right_hand = next((h for h in hands_data if h["label"] == "Right"), None)

        # ============ RIGHT HAND = CURSOR + SCROLL + VOLUME ============
        if right_hand is not None:
            g = right_hand["gesture"]
            lm = right_hand["lm"]

            if g == "MOVE":
                nx, ny = map_to_screen(lm[8][0], lm[8][1],
                                       x_lo, x_hi, y_lo, y_hi, screen_w, screen_h)
                fx, fy = cursor_filter.apply(nx, ny)
                ctrl.move(fx, fy)

            if g == "SCROLL":
                anchor = scroll_track.get("anchor_y")
                if anchor is None:
                    anchor = lm[12][1]
                    scroll_track["anchor_y"] = anchor
                ctrl.scroll_joystick(lm[12][1], anchor)
            else:
                scroll_track.pop("anchor_y", None)
                ctrl.scroll_reset()

            if g == "THUMB_UP":
                if thumb_stab.update(g):
                    ctrl.volume_step(up=True)
            elif g == "THUMB_DOWN":
                if thumb_stab.update(g):
                    ctrl.volume_step(up=False)
            else:
                thumb_stab.update(g)

        # ============ LEFT HAND = CLICKS + FIST HOLD + DRAG + RIGHT CLICK + PALM ============
        if left_hand is not None:
            g = left_hand["gesture"]

            # ---- OK = single/double click ----
            if g == "OK_CLICK":
                if click_stab.update(g):
                    r = ctrl.click()
                    if r == "double":
                        print("DOUBLE CLICK")
            else:
                click_stab.reset()

            # ---- FIST = hold left button (release on unfist) ----
            if g == "FIST":
                ctrl.left_press()
                cv2.putText(canvas, "HOLD", (rw - 160, 85),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
            else:
                if ctrl.hold_active:
                    ctrl.left_release()

            # ---- PINCH = drag ----
            if g == "PINCH":
                if drag_stab.update(g):
                    ctrl.drag_start()
            else:
                if ctrl.dragging:
                    ctrl.drag_end()
                drag_stab.update("NONE")

            # ---- PINKY only = right click ----
            if g == "PINKY":
                if right_stab.update(g):
                    ctrl.right_click()
                    cv2.putText(canvas, "RIGHT CLICK", (rw - 220, 55),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            else:
                right_stab.update(g)

            # ---- PALM = play/pause ----
            if g == "PALM":
                if palm_stab.update(g):
                    ctrl.play_pause()
            else:
                palm_stab.update(g)

        else:
            # Left hand disappeared — release any held button
            if ctrl.hold_active:
                ctrl.left_release()

        # ============ PREVIEW ============
        if config.SHOW_PREVIEW:
            if config.SHOW_FPS:
                cv2.putText(canvas, f"FPS {int(fps)}",
                            (rw - 110, 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            disp = cv2.resize(canvas,
                              (config.PREVIEW_WIDTH, config.PREVIEW_HEIGHT),
                              interpolation=cv2.INTER_LINEAR)
            cv2.imshow("Gesture Laptop Control", disp)
            if cv2.waitKey(1) & 0xFF == 27:
                break
        else:
            if cv2.waitKey(1) & 0xFF == 27:
                break

    stop_flag.set()
    # Safety: release any held button on exit
    if ctrl.hold_active:
        ctrl.left_release()
    landmarker.close()
    cv2.destroyAllWindows()
    log("Session end")


if __name__ == "__main__":
    main()
