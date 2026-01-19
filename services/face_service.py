# app/services/face_service.py
import cv2
import os
import uuid
from .image_utils import crop_face,normalize_face,enhance_face,sharpen
from core.tracker import FaceTracker
from core.detector import FaceDetector
from core.embedder import FaceEmbedder
from .faiss_service import FaissService
from .alert_service import send_telegram_alert
from core.session import UnknownSessionManager
from services.alert_guard import should_log_unknown,should_log_unknown_face
from db.crud import create_face_log
from .upload_service import upload_face_image
from .stream_service import StreamProcessor

class FaceService:
    def __init__(self, threshold=0.6, camera_code="cam_01"):
        self.detector = FaceDetector()
        self.embedder = FaceEmbedder()
        self.faiss = FaissService()
        self.threshold = threshold
        self.camera_code = camera_code
        self.tracker = FaceTracker()
        self.session_mgr = UnknownSessionManager()
        self.stream = StreamProcessor(skip=3)
        self.last_embeddings = {}  

    # =========================
    # ADD KNOWN FACE
    # =========================
    def add_face(self, image_path: str, user_code: str):
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Image not found")

        faces = self.detector.detect(img)
        if not faces:
            raise ValueError("No face detected")

        embedding = self.embedder.get_embedding(faces[0])
        self.faiss.add(embedding, user_code)

        return {
            "status": "added",
            "user_code": user_code
        }

    # =========================
    # RECOGNIZE FACE
    # =========================
    def recognize(self, image_path: str):
     img = cv2.imread(image_path)
     if img is None:
        return {"status": "image_not_found"}

     faces = self.detector.detect(img)
     if not faces:
        return {"status": "no_face"}

     detections = []

    # =========================
    # BUILD DETECTIONS
    # =========================
     for face in faces:
        x1, y1, x2, y2 = map(int, face.bbox)
        if track_id not in self.last_embeddings:
           embedding = self.embedder.get_embedding(face)
           self.last_embeddings[track_id] = embedding
        else:
           embedding = self.last_embeddings[track_id]

        detections.append({
            "box": [x1, y1, x2, y2],
            "embedding": embedding
        })

    # =========================
    # TRACK UPDATE
    # =========================
     tracks = self.tracker.update(detections)

     results = []

    # =========================
    # PROCESS TRACKS
    # =========================
     for track_id, track in tracks.items():

        if track.get("logged", False):
            continue

        embedding = track["embedding"]
        box = track["box"]

        user_code, score = self.faiss.search(embedding)

        x1, y1, x2, y2 = box

        # =========================
        # UNKNOWN
        # =========================
        if user_code is None or score < self.threshold:

            if should_log_unknown(self.camera_code) and should_log_unknown_face(embedding):
                os.makedirs("data/faces/unknown", exist_ok=True)
                filename = f"data/faces/unknown/{uuid.uuid4()}.jpg"

                face_img = crop_face(img, box)
                session = self.session_mgr.start_or_update(track_id=track_id,face_img=face_img,box=box,score=score,embedding=embedding)
                cv2.imwrite(filename, face_img)
                image_url = upload_face_image(filename)
                if not session["telegram_sent"]:
                   send_telegram_alert(image_url=image_url)
                   session["telegram_sent"] = True
                track["logged"] = True
                closed_sessions = self.session_mgr.close_expired()
                for session in closed_sessions:
                 best = self.session_mgr.select_best_face(session)

                 filename = f"data/faces/unknown/{uuid.uuid4()}.jpg"
                 cv2.imwrite(filename, best["img"])

                 image_url = upload_face_image(filename)

                 if not session["telegram_sent"]:
                     send_telegram_alert(image_url=image_url)
                     session["telegram_sent"] = True

                 create_face_log(
                     user_code=None,
                     status="unknown",
                     score=float(best["score"]),
                     camera_code=self.camera_code,
                     image_url=image_url
                 )

                # create_face_log(
                #     user_code=None,
                #     status="unknown",
                #     score=float(score),
                #     camera_code=self.camera_code,
                #     image_url=image_url
                # )

            
            
            results.append({
                "track_id": track_id,
                "status": "unknown",
                "score": float(score),
                "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
            })
            continue

        # =========================
        # KNOWN
        # =========================
        create_face_log(
            user_code=user_code,
            status="known",
            score=float(score),
            camera_code=self.camera_code,
            image_url=None
        )

        closed_sessions = self.session_mgr.close_expired()
        if track.get("logged", False):
          pass
        for s in closed_sessions:
        #   save_unknown_session(s)
           print("CLOSED SESSION:", s)

        results.append({
            "track_id": track_id,
            "status": "known",
            "user_code": user_code,
            "score": float(score),
            "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
        })

     return {
        "faces_detected": len(faces),
        "tracks_active": len(tracks),
        "results": results
    }
     
     
    def process_frame(self, frame):
      if frame is None:
        return {"status": "empty_frame"}

      faces = self.detector.detect(frame)
      if not faces:
        # vẫn cần close session nếu người rời đi
          closed_sessions = self.session_mgr.close_expired()
          for s in closed_sessions:
              best = self.session_mgr.select_best_face(s)

              filename = f"data/faces/unknown/{uuid.uuid4()}.jpg"
              cv2.imwrite(filename, best["img"])
              image_url = upload_face_image(filename)

              if not s["telegram_sent"]:
                  send_telegram_alert(image_url=image_url)
                  s["telegram_sent"] = True

              create_face_log(
                  user_code=None,
                  status="unknown",
                  score=float(best["score"]),
                  camera_code=self.camera_code,
                  image_url=image_url
              )

          return {"faces_detected": 0}

    # =========================
    # BUILD DETECTIONS
    # =========================
      detections = []
      for face in faces:
          x1, y1, x2, y2 = map(int, face.bbox)
          embedding = self.embedder.get_embedding(face)

          detections.append({
              "box": [x1, y1, x2, y2],
              "embedding": embedding
          })

    # =========================
    # TRACK UPDATE
    # =========================
      tracks = self.tracker.update(detections)

      results = []

    # =========================
    # PROCESS TRACKS
    # =========================
      for track_id, track in tracks.items():

          if track.get("logged", False):
            continue

          embedding = track["embedding"]
          box = track["box"]
          x1, y1, x2, y2 = box

          user_code, score = self.faiss.search(embedding)

        # =========================
        # UNKNOWN
        # =========================
          if user_code is None or score < self.threshold:

              if should_log_unknown(self.camera_code) and should_log_unknown_face(embedding):

                  face_img = crop_face(frame, box)
                  if face_img is None:
                      continue
                #   face_img = normalize_face(face_img, size=160)
                #   face_img = enhance_face(face_img)
                #   face_img = sharpen(face_img)
                  session = self.session_mgr.start_or_update(
                      track_id=track_id,
                      face_img=face_img,
                      box=box,
                      score=score,
                      embedding=embedding
                  )

                # chỉ gửi telegram 1 lần / session
                  if not session["telegram_sent"]:
                      filename = f"data/faces/unknown/{uuid.uuid4()}.jpg"
                      cv2.imwrite(filename, face_img)
                      image_url = upload_face_image(filename)

                      send_telegram_alert(image_url=image_url)
                      session["telegram_sent"] = True

              track["logged"] = True

              results.append({
                  "track_id": track_id,
                  "status": "unknown",
                  "score": float(score),
                  "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
              })
              continue

        # =========================
        # KNOWN
        # =========================
          create_face_log(
              user_code=user_code,
              status="known",
              score=float(score),
              camera_code=self.camera_code,
              image_url=None
          )

          track["logged"] = True

          results.append({
              "track_id": track_id,
              "status": "known",
              "user_code": user_code,
              "score": float(score),
              "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
          })

    # =========================
    # CLOSE EXPIRED SESSIONS
    # =========================
      closed_sessions = self.session_mgr.close_expired()
      for s in closed_sessions:
          best = self.session_mgr.select_best_face(s)

          filename = f"data/faces/unknown/{uuid.uuid4()}.jpg"
          cv2.imwrite(filename, best["img"])
          image_url = upload_face_image(filename)

          if not s["telegram_sent"]:
              send_telegram_alert(image_url=image_url)
              s["telegram_sent"] = True

          create_face_log(
              user_code=None,
              status="unknown",
              score=float(best["score"]),
              camera_code=self.camera_code,
              image_url=image_url
          )

      return {
          "faces_detected": len(faces),
          "tracks_active": len(tracks),
          "results": results
      }
    # def cleanup(self):
    #    self.last_embeddings.clear()
    #    self.tracker.reset()


        

