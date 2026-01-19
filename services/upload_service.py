import uuid
from db.supabase_client import supabase

def upload_face_image(local_path):
    file_name = f"unknown/{uuid.uuid4()}.jpg"

    with open(local_path, "rb") as f:
        supabase.storage.from_("face-images").upload(
            file_name,
            f,
            {"content-type": "image/jpeg"}
        )

    public_url = supabase.storage.from_("face-images").get_public_url(file_name)
    return public_url