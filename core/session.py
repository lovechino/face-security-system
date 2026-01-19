# services/unknown_session_manager.py
import time
import uuid

class UnknownSessionManager:
    def __init__(self, expire_seconds=5, max_faces=10):
        self.sessions = {}
        self.expire_seconds = expire_seconds
        self.max_faces = 5

    # =========================
    # START OR UPDATE SESSION
    # =========================
    def start_or_update(self, track_id, face_img, box, score, embedding):
        now = time.time()

        if track_id not in self.sessions:
            self.sessions[track_id] = {
                "id": str(uuid.uuid4()),
                "track_id": track_id,
                "faces": [],
                "start_time": now,
                "last_seen": now,
                "telegram_sent": False
            }

        session = self.sessions[track_id]
        session["last_seen"] = now

        # Giới hạn số face lưu (chống leak RAM)
        if len(session["faces"]) < self.max_faces:
            session["faces"].append({
                "img": face_img,
                "box": box,
                "score": float(score),
                "embedding": embedding,
                "time": now
            })

        return session

    # =========================
    # CLOSE EXPIRED SESSIONS
    # =========================
    def close_expired(self):
        now = time.time()
        closed = []

        for track_id in list(self.sessions.keys()):
            session = self.sessions[track_id]
            if now - session["last_seen"] > self.expire_seconds:
                closed.append(session)
                del self.sessions[track_id]

        return closed

    # =========================
    # SELECT BEST FACE
    # =========================
    def select_best_face(self, session):
        """
        Chọn face tốt nhất:
        - score cao nhất
        """
        if not session["faces"]:
            return None

        best = max(session["faces"], key=lambda f: f["score"])
        return best

    # =========================
    # FORCE CLEAN (OPTIONAL)
    # =========================
    def reset(self):
        self.sessions.clear()
