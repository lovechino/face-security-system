# services/stream_service.py
import cv2

class StreamProcessor:
    def __init__(self, skip=3, resize_width=640):
        self.skip = skip
        self.resize_width = resize_width
        self.frame_count = 0

    def should_process(self):
        self.frame_count += 1
        return self.frame_count % self.skip == 0

    def preprocess(self, frame):
        h, w = frame.shape[:2]

        if w > self.resize_width:
            ratio = self.resize_width / w
            frame = cv2.resize(frame, (0, 0), fx=ratio, fy=ratio)

        return frame
