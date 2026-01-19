import numpy as np

class FaceEmbedder:
    def get_embedding(self, face):
        emb = face.embedding
        return emb / np.linalg.norm(emb)