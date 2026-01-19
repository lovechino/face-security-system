# app/api/faces.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import shutil
import uuid
from services.face_service import FaceService
import os

router = APIRouter(prefix="/faces", tags=["Faces"])
service = FaceService()


TMP_DIR = "data/tmp"
os.makedirs(TMP_DIR, exist_ok=True)


@router.post("/register")
async def register_face(
    user_id: str = Form(...),
    image: UploadFile = File(...)
):
    temp_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}.jpg")

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        return service.add_face(temp_path, user_id)

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    



# @router.post("/recognize")
# async def recognize_face(image: UploadFile = File(...)):
#     temp_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}.jpg")

#     try:
#         with open(temp_path, "wb") as buffer:
#             shutil.copyfileobj(image.file, buffer)

#         return service.recognize(temp_path)

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))



@router.post("/recognize")
async def recognize_face(file: UploadFile = File(...)):
    # 🔥 kiểm tra
    if not file.content_type.startswith("image/"):
        return {"error": "Invalid file type"}

    filename = f"{uuid.uuid4()}.jpg"
    temp_path = os.path.join(TMP_DIR, filename)

    with open(temp_path, "wb") as f:
        f.write(await file.read())

    result = service.recognize(temp_path)
    print(result)
    return result


@router.post("/test")
async def test(file: UploadFile = File(...)):
    return {
        "filename": file.filename,
        "content_type": file.content_type
    }