import numpy as np

from src.utils.helpers import compare_embeddings

embedding1 = np.random.rand(512)

embedding2 = embedding1.copy()

score = compare_embeddings(
    embedding1,
    embedding2
)

print(score)