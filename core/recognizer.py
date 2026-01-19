import numpy as np

class FaceRecognizer:
    def __init__(self, threshold=0.6):
        self.threshold = threshold

    def cosine_similarity(self, a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    def recognize(self, query_embedding, db_embeddings):
        best_score = 0
        best_id = None

        for user_id, emb in db_embeddings.items():
            score = self.cosine_similarity(query_embedding, emb)
            if score > best_score:
                best_score = score
                best_id = user_id

        if best_score < self.threshold:
            return "UNKNOWN", best_score
        return best_id, best_score