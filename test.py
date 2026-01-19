# import onnx
# import onnxruntime
# print("onnx OK", onnx.__version__)
# print("onnxruntime OK")


# import cv2
# from websocket import create_connection

# ws = create_connection("ws://localhost:8000/ws/camera/cam_test")

# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # resize nhẹ cho đỡ lag
#     frame = cv2.resize(frame, (640, 480))

#     _, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
#     ws.send_binary(buf.tobytes())

#     try:
#         ws.settimeout(0.01)
#         msg = ws.recv()
#         print("EVENT:", msg)
#     except:
#         pass

# cap.release()
# ws.close()

