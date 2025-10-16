from __future__ import annotations
from typing import Generator, Optional
import cv2
import time

from .detection import DetectionService


class StreamManager:
    def __init__(self):
        self.detector = DetectionService()

    def open_capture(self, feed_url: Optional[str] = None):
        if feed_url:
            cap = cv2.VideoCapture(feed_url)
        else:
            cap = cv2.VideoCapture(0)
        return cap

    def mjpeg_generator(self, feed_url: Optional[str] = None) -> Generator[bytes, None, None]:
        cap = self.open_capture(feed_url)
        if not cap.isOpened():
            # yield a blank frame message
            time.sleep(0.5)
            yield b""
            return

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.05)
                    continue
                detections = self.detector.detect(frame)
                frame_annotated = self.detector.annotate(frame, detections)
                ret, buffer = cv2.imencode('.jpg', frame_annotated)
                if not ret:
                    continue
                jpg_bytes = buffer.tobytes()
                yield (b"--frame\r\n"
                       b"Content-Type: image/jpeg\r\n\r\n" + jpg_bytes + b"\r\n")
        finally:
            cap.release()
