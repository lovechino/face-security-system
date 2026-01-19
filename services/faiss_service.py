# app/services/faiss_service.py
import faiss
import numpy as np
import os
import pickle

class FaissService:
    def __init__(self, dim=512, index_path="data/embeddings/faiss.index"):
        self.dim = dim
        self.index_path = index_path
        self.id_map_path = index_path + ".ids"

        self.index = faiss.IndexFlatIP(dim)
        self.ids = []

        if os.path.exists(index_path):
            self.load()

    def normalize(self, v):
        return v / np.linalg.norm(v)

    def add(self, embedding, user_id):
        emb = self.normalize(np.array(embedding)).astype("float32")
        self.index.add(emb.reshape(1, -1))
        self.ids.append(user_id)
        self.save()

    def search(self, embedding, top_k=1):
        if self.index.ntotal == 0:
            return None, 0.0

        emb = self.normalize(np.array(embedding)).astype("float32")
        D, I = self.index.search(emb.reshape(1, -1), top_k)

        best_score = float(D[0][0])
        best_id = self.ids[I[0][0]]

        return best_id, best_score

    def save(self):
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        with open(self.id_map_path, "wb") as f:
            pickle.dump(self.ids, f)

    def load(self):
        self.index = faiss.read_index(self.index_path)
        with open(self.id_map_path, "rb") as f:
            self.ids = pickle.load(f)
