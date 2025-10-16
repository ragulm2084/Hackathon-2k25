from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Tuple, Dict, Any
import time
import os
from pathlib import Path
import uuid

import numpy as np
import cv2

try:
    from ultralytics import YOLO  # type: ignore
except Exception:
    YOLO = None  # type: ignore

from ..config import get_settings


@dataclass
class Detection:
    label: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    severity: str  # red/yellow/green


class Detector:
    def __init__(self) -> None:
        settings = get_settings()
        self.backend = settings.DETECTION_BACKEND
        self.model = None
        if self.backend == "ultralytics" and YOLO is not None and settings.YOLO_MODEL_PATH:
            try:
                self.model = YOLO(settings.YOLO_MODEL_PATH)
            except Exception:
                self.backend = "mock"
        else:
            self.backend = "mock"

    def infer(self, frame: np.ndarray) -> List[Detection]:
        if self.backend == "mock":
            # Produce a synthetic low-frequency warning for demo
            now = int(time.time())
            if now % 7 == 0:
                h, w = frame.shape[:2]
                return [
                    Detection(label="ppe_violation:helmet", confidence=0.82, bbox=(10, 10, min(200, w-1), min(200, h-1)), severity="red")
                ]
            return []

        # Ultralytics inference path
        results = self.model(frame)  # type: ignore
        detections: List[Detection] = []
        for r in results:
            for b in r.boxes:  # type: ignore
                cls = int(b.cls)
                conf = float(b.conf)
                x1, y1, x2, y2 = map(int, b.xyxy[0].tolist())
                label = r.names.get(cls, str(cls))  # type: ignore
                severity = "yellow"
                if "no_helmet" in label or "violation" in label:
                    severity = "red"
                detections.append(Detection(label=label, confidence=conf, bbox=(x1, y1, x2, y2), severity=severity))
        return detections


class StreamWithDetections:
    def __init__(self, source: Optional[str] = None) -> None:
        self.source = source
        if source is None or source == "":
            self.cap = cv2.VideoCapture(0)
        else:
            self.cap = cv2.VideoCapture(source)
        self.detector = Detector()
        self.snapshot_dir = Path(get_settings().SNAPSHOT_DIR)
        self.snapshot_dir.mkdir(parents=True, exist_ok=True)
        self.last_detections: List[Detection] = []
        self.last_snapshot_path: Optional[str] = None

    def __iter__(self):
        return self

    def __next__(self) -> bytes:
        ok, frame = self.cap.read()
        if not ok:
            # Sleep briefly and raise StopIteration to end stream in generators
            time.sleep(0.03)
            raise StopIteration

        detections = self.detector.infer(frame)
        self.last_detections = detections

        # Draw overlays
        for d in detections:
            x1, y1, x2, y2 = d.bbox
            color = (0, 255, 0) if d.severity == "green" else (0, 255, 255) if d.severity == "yellow" else (0, 0, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{d.label} {d.confidence:.2f}", (x1, max(0, y1-10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Save snapshot if red severity
        snapshot_path: Optional[str] = None
        if any(d.severity == "red" for d in detections):
            filename = self.snapshot_dir / f"alert_{uuid.uuid4().hex}.jpg"
            cv2.imwrite(str(filename), frame)
            # Expose public URL path served by FastAPI static mount
            snapshot_path = f"/snapshots/{filename.name}"
        self.last_snapshot_path = snapshot_path

        # Encode as JPEG for streaming
        _, buffer = cv2.imencode('.jpg', frame)
        return bytes(buffer)

    def release(self) -> None:
        try:
            self.cap.release()
        except Exception:
            pass
