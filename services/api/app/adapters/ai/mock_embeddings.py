import math
import re

from app.domain.vector import Embedder


class MockEmbedder(Embedder):
    """Deterministic local embeddings with useful lexical similarity for tests."""

    def __init__(self, dimension: int = 16):
        if dimension < 2:
            raise ValueError("Embedding dimension must be at least 2")
        self.dimension = dimension

    def embed(self, text: str) -> list[float]:
        values = [0.0] * self.dimension
        for token in re.findall(r"[a-z0-9]+", text.lower()):
            index = sum(ord(character) for character in token) % self.dimension
            values[index] += 1.0
        norm = math.sqrt(sum(value * value for value in values))
        return [value / norm for value in values] if norm else values
