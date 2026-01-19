import numpy as np
import cv2
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.face_service import FaceService

router = APIRouter()


@router.websocket("/ws/camera/{camera_code}")
async def camera_ws(ws: WebSocket, camera_code: str):
    await ws.accept()

    print(f"[WS] camera connected: {camera_code}")

    # Mỗi camera = 1 FaceService riêng
    face_service = FaceService(camera_code=camera_code)

    try:
        while True:
            # =========================
            # RECEIVE FRAME (bytes)
            # =========================
            data = await ws.receive_bytes()

            # =========================
            # DECODE IMAGE
            # =========================
            np_arr = np.frombuffer(data, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if frame is None:
                await ws.send_json({"status": "invalid_frame"})
                continue

            # =========================
            # PROCESS FRAME
            # =========================
            result = face_service.process_frame(frame)

            # =========================
            # SEND RESULT
            # =========================
            await ws.send_json(result)

    except WebSocketDisconnect:
        print(f"[WS] disconnected camera={camera_code}")

    except Exception as e:
        print(f"[WS ERROR] camera={camera_code} -> {e}")

    finally:
        print(f"[WS] cleanup camera={camera_code}")