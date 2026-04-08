import time
import os
from collections import deque

import cv2
import numpy as np
from ultralytics import YOLO


class ParkingSpot:
    next_id = 1

    def __init__(self, cx, cy, w, h, taken=False):
        self.id = f"P{ParkingSpot.next_id}"
        ParkingSpot.next_id += 1
        self.cx = float(cx)
        self.cy = float(cy)
        self.w = float(w)
        self.h = float(h)
        self.taken = taken
        self.pending = False
        self.pending_start = 0.0
        self.last_seen = time.time()
        self.times_seen = 1
        self.history = deque(maxlen=30)
        self.confirmed = False

    @property
    def bbox(self):
        return (
            int(self.cx - self.w / 2),
            int(self.cy - self.h / 2),
            int(self.cx + self.w / 2),
            int(self.cy + self.h / 2),
        )


class ParkingAI:
    MATCH_MAX_DIST = 120
    SPOT_GRACE_PERIOD = 0.5
    MIN_CONFIRM_FRAMES = 2
    MERGE_INTERVAL = 10
    PRUNE_INTERVAL = 5
    POSITION_SMOOTHING = 0.3

    def __init__(self, model_name="yolo11n.pt"):
        print("Loading car detection model...")
        self.model = YOLO(model_name)
        print("Car model ready.")

        # Try to load the parking spot model (detects empty + occupied spots)
        self.spot_model = None
        spot_model_path = os.path.join(os.path.dirname(__file__), "parking_spot.pt")
        if os.path.exists(spot_model_path):
            print("Loading parking spot model...")
            self.spot_model = YOLO(spot_model_path)
            print("Parking spot model ready!")
        else:
            print("No parking_spot.pt found — empty spot detection disabled.")
            print("Train one with: python3 train_parking_model.py")

        self.spots = []
        self.cars = []
        self.empty_detections = []
        self.calibrated = False
        self.frame_count = 0
        self.last_events = []

    def detect_cars(self, frame):
        results = self.model(frame, verbose=False, conf=0.40, iou=0.4)
        raw_cars = []

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                if cls_id in [2, 5, 7]:
                    coords = [int(v) for v in box.xyxy[0].tolist()]
                    w = coords[2] - coords[0]
                    h = coords[3] - coords[1]

                    if w * h < 1200:
                        continue

                    aspect = max(w, h) / max(min(w, h), 1)
                    if aspect > 3.5:
                        continue

                    raw_cars.append(coords)

        self.cars = raw_cars
        return self.cars

    def detect_parking_spots(self, frame):
        """Use the custom parking spot model to find empty spots."""
        if self.spot_model is None:
            self.empty_detections = []
            return []

        results = self.spot_model(frame, verbose=False, conf=0.35, iou=0.4)
        empties = []

        for r in results:
            names = r.names
            for box in r.boxes:
                cls_id = int(box.cls[0])
                cls_name = names.get(cls_id, "").lower()
                coords = [int(v) for v in box.xyxy[0].tolist()]

                if "empty" in cls_name or "free" in cls_name:
                    empties.append(coords)

        self.empty_detections = empties
        return empties

    def _compute_current_detections(self, frame):
        """Cars (taken) + AI-detected empty spots (open)."""
        detections = []

        # Layer 1: Every detected car
        for car in self.cars:
            cx = (car[0] + car[2]) / 2.0
            cy = (car[1] + car[3]) / 2.0
            cw = float(car[2] - car[0])
            ch = float(car[3] - car[1])
            detections.append({"cx": cx, "cy": cy, "w": cw, "h": ch, "taken": True})

        # Layer 2: Custom parking spot model (every 3rd frame)
        if self.spot_model is not None and self.frame_count % 3 == 0:
            self.detect_parking_spots(frame)

        for empty in self.empty_detections:
            cx = (empty[0] + empty[2]) / 2.0
            cy = (empty[1] + empty[3]) / 2.0
            ew = float(empty[2] - empty[0])
            eh = float(empty[3] - empty[1])

            overlaps = False
            for d in detections:
                dist = ((d["cx"] - cx) ** 2 + (d["cy"] - cy) ** 2) ** 0.5
                if dist < (d["w"] + ew) * 0.3:
                    overlaps = True
                    break
            if not overlaps:
                detections.append({"cx": cx, "cy": cy, "w": ew, "h": eh, "taken": False})

        return detections

    def _match_and_update(self, detections):
        """Match detections to tracked spots with position smoothing."""
        now = time.time()
        matched_old = set()
        matched_new = set()

        pairs = []
        for i, det in enumerate(detections):
            for j, spot in enumerate(self.spots):
                dist = ((det["cx"] - spot.cx) ** 2 + (det["cy"] - spot.cy) ** 2) ** 0.5
                pairs.append((dist, i, j))
        pairs.sort()

        for dist, di, si in pairs:
            if di in matched_new or si in matched_old:
                continue
            if dist > self.MATCH_MAX_DIST:
                break

            det = detections[di]
            spot = self.spots[si]

            # Smooth position update
            alpha = self.POSITION_SMOOTHING
            spot.cx = spot.cx * alpha + det["cx"] * (1 - alpha)
            spot.cy = spot.cy * alpha + det["cy"] * (1 - alpha)
            spot.w = spot.w * alpha + det["w"] * (1 - alpha)
            spot.h = spot.h * alpha + det["h"] * (1 - alpha)

            spot.last_seen = now
            spot.times_seen += 1
            is_taken = det.get("taken", True)
            spot.history.append(is_taken)

            if not spot.confirmed and spot.times_seen >= self.MIN_CONFIRM_FRAMES:
                spot.confirmed = True

            self._evaluate_status(spot)
            matched_new.add(di)
            matched_old.add(si)

        # Unmatched old spots
        for j, spot in enumerate(self.spots):
            if j not in matched_old:
                if now - spot.last_seen < self.SPOT_GRACE_PERIOD:
                    spot.history.append(False)
                    self._evaluate_status(spot)

        # New detections
        for i, det in enumerate(detections):
            if i not in matched_new:
                is_taken = det.get("taken", True)
                spot = ParkingSpot(det["cx"], det["cy"], det["w"], det["h"], taken=is_taken)
                spot.last_seen = now
                spot.history.append(is_taken)
                self.spots.append(spot)

    def _evaluate_status(self, spot):
        if len(spot.history) < 4:
            return
        ratio = sum(spot.history) / len(spot.history)
        now = time.time()

        if ratio > 0.6:
            if spot.pending:
                spot.pending = False
            if not spot.taken:
                spot.taken = True
                self.last_events.append({"spot_id": spot.id, "event": "taken"})
        elif ratio < 0.25:
            if spot.taken:
                if not spot.pending:
                    spot.pending = True
                    spot.pending_start = now
                elif now - spot.pending_start > 2.0:
                    spot.taken = False
                    spot.pending = False
                    self.last_events.append({"spot_id": spot.id, "event": "opened"})

    def _merge_overlapping(self):
        if len(self.spots) < 2:
            return

        to_remove = set()
        for i in range(len(self.spots)):
            if i in to_remove:
                continue
            for j in range(i + 1, len(self.spots)):
                if j in to_remove:
                    continue

                si = self.spots[i]
                sj = self.spots[j]

                ix1 = max(si.cx - si.w/2, sj.cx - sj.w/2)
                iy1 = max(si.cy - si.h/2, sj.cy - sj.h/2)
                ix2 = min(si.cx + si.w/2, sj.cx + sj.w/2)
                iy2 = min(si.cy + si.h/2, sj.cy + sj.h/2)

                if ix1 < ix2 and iy1 < iy2:
                    intersection = (ix2 - ix1) * (iy2 - iy1)
                    area_i = si.w * si.h
                    area_j = sj.w * sj.h
                    union = area_i + area_j - intersection
                    iou = intersection / union if union > 0 else 0

                    if iou > 0.3:
                        if si.times_seen >= sj.times_seen:
                            to_remove.add(j)
                        else:
                            to_remove.add(i)

        if to_remove:
            self.spots = [s for idx, s in enumerate(self.spots) if idx not in to_remove]

    def _prune_weak(self):
        now = time.time()
        self.spots = [
            s for s in self.spots
            if now - s.last_seen < self.SPOT_GRACE_PERIOD
        ]

    def calibrate(self, frame):
        self.spots.clear()
        self.last_events.clear()
        ParkingSpot.next_id = 1
        self.detect_cars(frame)
        if len(self.cars) == 0:
            return {"ok": False, "message": "No vehicles found."}
        detections = self._compute_current_detections(frame)
        now = time.time()
        for det in detections:
            is_taken = det.get("taken", True)
            spot = ParkingSpot(det["cx"], det["cy"], det["w"], det["h"], taken=is_taken)
            spot.last_seen = now
            spot.history.append(is_taken)
            self.spots.append(spot)
        self.calibrated = True
        return {"ok": True, "message": f"Tracking {len(self.spots)} vehicles."}

    def process_frame(self, frame):
        self.frame_count += 1
        self.last_events = []

        self.detect_cars(frame)

        # Auto-calibrate on first detection
        if not self.calibrated and len(self.cars) > 0:
            self.calibrated = True

        if self.calibrated:
            detections = self._compute_current_detections(frame)
            self._match_and_update(detections)

            if self.frame_count % self.MERGE_INTERVAL == 0:
                self._merge_overlapping()
            if self.frame_count % self.PRUNE_INTERVAL == 0:
                self._prune_weak()

        return self.get_state()

    def reset(self):
        self.spots.clear()
        self.cars.clear()
        self.empty_detections.clear()
        self.calibrated = False
        self.frame_count = 0
        self.last_events.clear()
        ParkingSpot.next_id = 1

    def add_spot(self, cx, cy, w, h):
        spot = ParkingSpot(cx, cy, w, h, taken=False)
        spot.last_seen = time.time()
        spot.confirmed = True
        self.spots.append(spot)
        if not self.calibrated:
            self.calibrated = True
        return {"ok": True, "spot_id": spot.id, "total": len(self.spots)}

    def remove_spot_at(self, cx, cy):
        if not self.spots:
            return {"ok": False}
        best_idx = None
        best_dist = float('inf')
        for i, s in enumerate(self.spots):
            d = ((s.cx - cx) ** 2 + (s.cy - cy) ** 2) ** 0.5
            if d < best_dist:
                best_dist = d
                best_idx = i
        if best_idx is not None and best_dist < 100:
            removed = self.spots.pop(best_idx)
            return {"ok": True, "removed": removed.id, "total": len(self.spots)}
        return {"ok": False}

    @property
    def taken_spots(self):
        return [s for s in self.spots if s.taken and s.confirmed]

    @property
    def open_spots(self):
        return [s for s in self.spots if not s.taken and not s.pending and s.confirmed]

    @property
    def pending_spots(self):
        return [s for s in self.spots if s.pending and s.confirmed]

    def get_state(self):
        confirmed = [s for s in self.spots if s.confirmed]
        unconfirmed = len(self.spots) - len(confirmed)

        avg_conf = np.mean([sum(s.history)/len(s.history) for s in confirmed if len(s.history) > 0]) if confirmed else 0

        # Print debug to terminal every 10 frames
        if self.frame_count % 10 == 0 and self.calibrated:
            print(
                f"[Frame {self.frame_count}] "
                f"YOLO: {len(self.cars)} cars | "
                f"Confirmed: {len(confirmed)} spots "
                f"(taken={len(self.taken_spots)}, open={len(self.open_spots)}, pending={len(self.pending_spots)}) | "
                f"Unconfirmed: {unconfirmed} | "
                f"Spot model: {'active' if self.spot_model else 'off'} | "
                f"Avg rate: {avg_conf:.0%}"
            )

        return {
            "calibrated": self.calibrated,
            "taken": len(self.taken_spots),
            "open": len(self.open_spots),
            "pending": len(self.pending_spots),
            "total": len(confirmed),
            "cars_detected": len(self.cars),
            "debug": {
                "frame": self.frame_count,
                "yolo_raw": len(self.cars),
                "confirmed": len(confirmed),
                "unconfirmed": unconfirmed,
                "avg_detection_rate": round(avg_conf * 100),
                "model": "yolo11n",
                "spot_model": "active" if self.spot_model else "not loaded",
                "empty_spots_detected": len(self.empty_detections),
                "confidence_threshold": 0.40,
                "grace_period": self.SPOT_GRACE_PERIOD,
            },
            "spots": [
                {
                    "id": s.id,
                    "status": "pending" if s.pending else ("taken" if s.taken else "open"),
                    "cx": int(s.cx),
                    "cy": int(s.cy),
                    "w": int(s.w),
                    "h": int(s.h),
                }
                for s in confirmed
            ],
            "events": self.last_events,
        }
