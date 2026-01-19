import cv2
import numpy as np


def make_square_image(img):
    h, w = img.shape[:2]
    size = max(h, w)

    top = (size - h) // 2
    bottom = size - h - top
    left = (size - w) // 2
    right = size - w - left

    return cv2.copyMakeBorder(
        img,
        top,
        bottom,
        left,
        right,
        cv2.BORDER_CONSTANT,
        value=[0, 0, 0]  # nền đen
    )




def crop_face(
    img,
    bbox,
    margin_ratio=0.25,   # margin theo % size face
    make_square=True
):
    h, w = img.shape[:2]
    x1, y1, x2, y2 = map(int, bbox)

    face_w = x2 - x1
    face_h = y2 - y1

    if face_w <= 0 or face_h <= 0:
        return None

    # =========================
    # MARGIN THEO SIZE FACE
    # =========================
    mx = int(face_w * margin_ratio)
    my = int(face_h * margin_ratio)

    x1 = max(0, x1 - mx)
    y1 = max(0, y1 - my)
    x2 = min(w, x2 + mx)
    y2 = min(h, y2 + my)

    face = img[y1:y2, x1:x2]
    if face.size == 0:
        return None

    # =========================
    # MAKE SQUARE (OPTIONAL)
    # =========================
    if make_square:
        face = make_square_image(face)

    return face

def normalize_face(face, size=160):
    h, w = face.shape[:2]

    if min(h, w) < size:
        face = cv2.resize(face, (size, size), interpolation=cv2.INTER_CUBIC)
    else:
        face = cv2.resize(face, (size, size), interpolation=cv2.INTER_AREA)

    return face




def sharpen(face):
    kernel = np.array([
        [0, -1, 0],
        [-1, 5, -1],
        [0, -1, 0]
    ])
    return cv2.filter2D(face, -1, kernel)


def enhance_face(face):
    lab = cv2.cvtColor(face, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)

    merged = cv2.merge((l, a, b))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def save_face(path, face):
    cv2.imwrite(
        path,
        face,
        [cv2.IMWRITE_JPEG_QUALITY, 95]
    )
