import uuid
import time
import numpy as np

class FaceTracker:
    def __init__(self, max_lost=10, iou_threshold=0.3):
        self.tracks = {}  # track_id -> data
        self.max_lost = max_lost
        self.iou_threshold = iou_threshold

    def _iou(self, a, b):
        xA = max(a[0], b[0])
        yA = max(a[1], b[1])
        xB = min(a[2], b[2])
        yB = min(a[3], b[3])

        inter = max(0, xB - xA) * max(0, yB - yA)
        areaA = (a[2] - a[0]) * (a[3] - a[1])
        areaB = (b[2] - b[0]) * (b[3] - b[1])

        union = areaA + areaB - inter
        return inter / union if union > 0 else 0

    def update(self, detections):
        """
        detections: [
            {
                "box": [x1,y1,x2,y2],
                "embedding": np.ndarray
            }
        ]
        """
        updated = {}
        used_tracks = set()

        for det in detections:
            box = det["box"]
            embedding = det["embedding"]

            best_iou = 0
            best_id = None

            for tid, track in self.tracks.items():
                if tid in used_tracks:
                    continue

                iou = self._iou(box, track["box"])
                if iou > best_iou and iou >= self.iou_threshold:
                    best_iou = iou
                    best_id = tid

            if best_id:
                track = self.tracks[best_id]
                track["box"] = box
                # track["embedding"] = embedding
                track["lost"] = 0
                track["last_seen"] = time.time()

                updated[best_id] = track
                used_tracks.add(best_id)

            else:
                tid = str(uuid.uuid4())
                updated[tid] = {
                    "box": box,
                    "embedding": embedding,
                    "lost": 0,
                    "last_seen": time.time(),

                    # 🔥 QUAN TRỌNG
                    "logged": False,    # Supabase
                    "alerted": False    # Telegram
                }

        for tid, track in self.tracks.items():
            if tid not in used_tracks:
                track["lost"] += 1
                if track["lost"] <= self.max_lost:
                    updated[tid] = track

        self.tracks = updated
        return self.tracks
