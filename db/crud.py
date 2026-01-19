from .supabase_client import supabase

def create_face_log(
    user_code,
    status,
    score,
    camera_code,
    image_url
):
    data = {
        "user_code": user_code,
        "status": status,
        "score": score,
        "camera_code": camera_code,
        "image_url": image_url
    }

    supabase.table("face_logs").insert(data).execute()