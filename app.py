from services.face_service import FaceService
from fastapi.middleware.cors import CORSMiddleware
# service = FaceService()

# # Add known face
# service.add_face("data/faces/known/user1.jpg", "user_1")

# # Test recognition
# result = service.recognize("data/faces/test2.jpg")
# print(result)


from fastapi import FastAPI
from api.faces import router as faces_router
from api.ws_camera import router as ws
app = FastAPI(title="Face Security System")

app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],        # dev: cho tất cả
      allow_credentials=True,
     allow_methods=["*"],        # POST, GET, OPTIONS
     allow_headers=["*"],  
)

app.include_router(ws)

@app.get("/")
def root():
    return {"status": "Face Security API running"}



