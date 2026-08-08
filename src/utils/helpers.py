import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def compare_embeddings(stored_embedding, live_embedding):
    """
    Compare two face embeddings using cosine similarity.
    Returns:
        similarity_score (float)
    """

    stored_embedding = np.array(stored_embedding).reshape(1, -1)
    live_embedding = np.array(live_embedding).reshape(1, -1)

    score = cosine_similarity(
        stored_embedding,
        live_embedding
    )[0][0]

    return score