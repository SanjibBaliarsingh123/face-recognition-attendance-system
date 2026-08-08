import faiss
import numpy as np

from src.database.employee import get_all_embeddings

employees = get_all_embeddings()

embeddings = []
employee_ids = []

for emp in employees:

    embeddings.append(emp["embedding"])
    employee_ids.append(emp["employee_id"])

embeddings = np.array(
    embeddings,
    dtype=np.float32
)

index = faiss.IndexFlatIP(512)

index.add(embeddings)