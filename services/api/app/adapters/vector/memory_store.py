import math

from app.domain.vector import VectorRecord, VectorStore


class InMemoryVectorStore(VectorStore):
    def __init__(self):
        self._records: dict[str, VectorRecord] = {}

    def upsert(self, records: list[VectorRecord]) -> None:
        self._records.update({record.chunk_id: record for record in records})

    def query(self, course_id: str, vector: list[float], limit: int = 5) -> list[VectorRecord]:
        candidates = [record for record in self._records.values() if record.course_id == course_id]
        ranked = sorted(candidates, key=lambda record: self._cosine(record.vector, vector), reverse=True)
        return ranked[:limit]

    @staticmethod
    def _cosine(left: list[float], right: list[float]) -> float:
        if len(left) != len(right):
            return 0.0
        left_norm = math.sqrt(sum(value * value for value in left))
        right_norm = math.sqrt(sum(value * value for value in right))
        if not left_norm or not right_norm:
            return 0.0
        return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)
