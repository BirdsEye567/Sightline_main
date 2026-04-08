"""
Camera Manager — connects to IP cameras via RTSP and feeds frames to the AI.

Supports:
- RTSP streams (security cameras, IP cameras)
- HTTP MJPEG streams
- USB cameras (by index)
- Multiple cameras simultaneously, each linked to a lot

Usage:
    manager = CameraManager(ai, lot_manager)
    manager.add_camera("rtsp://192.168.1.100:554/stream", lot_id=1, name="Deck A - North")
    manager.add_camera("rtsp://192.168.1.101:554/stream", lot_id=1, name="Deck A - South")
    manager.add_camera("rtsp://192.168.1.102:554/stream", lot_id=2, name="Lot B")
    manager.start_all()
"""

import time
import threading
import cv2
import numpy as np
from typing import Dict, Optional


class Camera:
    """A single camera connection."""

    def __init__(self, source, lot_id: int, name: str = "Camera"):
        self.source = source
        self.lot_id = lot_id
        self.name = name
        self.cap = None
        self.running = False
        self.last_frame = None
        self.last_frame_time = 0
        self.fps = 0
        self.error = None
        self.frame_count = 0
        self._thread = None
        self._lock = threading.Lock()

    @property
    def connected(self):
        return self.cap is not None and self.cap.isOpened()

    def connect(self):
        """Connect to the camera source."""
        try:
            self.cap = cv2.VideoCapture(self.source)

            if not self.cap.isOpened():
                self.error = f"Could not open: {self.source}"
                print(f"[{self.name}] {self.error}")
                return False

            # Set buffer size to 1 for real-time (don't queue old frames)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            self.error = None
            print(f"[{self.name}] Connected to {self.source}")
            return True

        except Exception as e:
            self.error = str(e)
            print(f"[{self.name}] Connection error: {e}")
            return False

    def disconnect(self):
        """Disconnect from the camera."""
        self.running = False
        if self._thread:
            self._thread.join(timeout=3)
        if self.cap:
            self.cap.release()
            self.cap = None
        print(f"[{self.name}] Disconnected")

    def start(self, frame_callback=None, interval=0.3):
        """Start reading frames in a background thread."""
        if self.running:
            return

        if not self.connected:
            if not self.connect():
                return

        self.running = True
        self._thread = threading.Thread(
            target=self._read_loop,
            args=(frame_callback, interval),
            daemon=True,
        )
        self._thread.start()
        print(f"[{self.name}] Started reading frames (interval={interval}s)")

    def stop(self):
        """Stop reading frames."""
        self.running = False

    def get_frame(self):
        """Get the latest frame (thread-safe)."""
        with self._lock:
            return self.last_frame

    def _read_loop(self, callback, interval):
        """Continuously read frames from the camera."""
        reconnect_wait = 5

        while self.running:
            if not self.connected:
                print(f"[{self.name}] Reconnecting in {reconnect_wait}s...")
                time.sleep(reconnect_wait)
                self.connect()
                continue

            try:
                ret, frame = self.cap.read()

                if not ret or frame is None:
                    self.error = "Failed to read frame"
                    self.cap.release()
                    self.cap = None
                    continue

                with self._lock:
                    self.last_frame = frame
                    self.last_frame_time = time.time()
                    self.frame_count += 1

                self.error = None

                if callback:
                    callback(self, frame)

                time.sleep(interval)

            except Exception as e:
                self.error = str(e)
                print(f"[{self.name}] Read error: {e}")
                time.sleep(1)

    def to_dict(self):
        return {
            "name": self.name,
            "source": str(self.source),
            "lot_id": self.lot_id,
            "connected": self.connected,
            "running": self.running,
            "frame_count": self.frame_count,
            "fps": round(self.fps, 1),
            "error": self.error,
        }


class CameraManager:
    """Manages multiple cameras, each feeding into the AI for a specific lot."""

    def __init__(self, ai_engine, lot_manager_instance):
        self.cameras: Dict[str, Camera] = {}
        self.ai = ai_engine
        self.lot_manager = lot_manager_instance
        self._process_lock = threading.Lock()

    def add_camera(self, source, lot_id: int, name: str = None,
                   interval: float = 0.3) -> dict:
        """Add and start a new camera."""
        if name is None:
            name = f"Camera-{len(self.cameras) + 1}"

        cam_id = f"cam_{len(self.cameras)}_{lot_id}"

        camera = Camera(source, lot_id, name)
        self.cameras[cam_id] = camera

        # Start reading frames with AI processing callback
        camera.start(
            frame_callback=lambda cam, frame: self._process_frame(cam, frame),
            interval=interval,
        )

        return {"ok": True, "camera_id": cam_id, "name": name}

    def remove_camera(self, cam_id: str) -> dict:
        """Stop and remove a camera."""
        camera = self.cameras.get(cam_id)
        if not camera:
            return {"ok": False, "message": "Camera not found"}

        camera.disconnect()
        del self.cameras[cam_id]
        return {"ok": True, "removed": cam_id}

    def _process_frame(self, camera: Camera, frame):
        """Process a frame from a camera through the AI."""
        with self._process_lock:
            # Set the active lot for this camera
            prev_lot = self.lot_manager.active_lot_id
            self.lot_manager.set_active_lot(camera.lot_id)

            # Run AI detection
            state = self.ai.process_frame(frame)

            # Sync to database
            if state.get("calibrated"):
                self.lot_manager.sync_from_vision(state)

            # Restore previous active lot
            if prev_lot:
                self.lot_manager.set_active_lot(prev_lot)

    def get_all_status(self) -> list:
        """Get status of all cameras."""
        return [
            {"id": cam_id, **cam.to_dict()}
            for cam_id, cam in self.cameras.items()
        ]

    def stop_all(self):
        """Stop all cameras."""
        for cam in self.cameras.values():
            cam.stop()
        for cam in self.cameras.values():
            cam.disconnect()

    def start_all(self):
        """Start all cameras."""
        for cam in self.cameras.values():
            if not cam.running:
                cam.start(
                    frame_callback=lambda c, f: self._process_frame(c, f),
                )
