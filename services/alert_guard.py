# services/alert_guard.py
import time
import numpy as np
_last_unknown = {}

def should_log_unknown(camera_code, cooldown=30):
    now = time.time()
    last = _last_unknown.get(camera_code, 0)

    if now - last > cooldown:
        _last_unknown[camera_code] = now
        return True
    return False






UNKNOWN_CACHE = []  # [(embedding, timestamp)]
TTL = 60            # giữ unknown 60s
SIM_THRESHOLD = 0.9


def should_log_unknown_face(embedding):
    global UNKNOWN_CACHE
    now = time.time()

    # remove expired
    UNKNOWN_CACHE = [
        (emb, ts) for emb, ts in UNKNOWN_CACHE
        if now - ts < TTL
    ]

    for emb, _ in UNKNOWN_CACHE:
        sim = np.dot(emb, embedding)
        if sim > SIM_THRESHOLD:
            return False  # same unknown face

    UNKNOWN_CACHE.append((embedding, now))
    return True