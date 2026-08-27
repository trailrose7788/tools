import hashlib
import sqlite3
from pathlib import Path
from uuid import uuid4

from app.domain.documents import ParsedDocument
from app.domain.knowledge import Course, KnowledgeChunk, KnowledgeDocument, KnowledgeRepository


class SqliteKnowledgeRepository(KnowledgeRepository):
    def __init__(self, database_url: str):
        self._path = database_url.removeprefix("sqlite:///")
        self._uri = self._path == ":memory:"
        if self._uri:
            self._path = "file:lectureai-knowledge?mode=memory&cache=shared"
            self._anchor = sqlite3.connect(self._path, uri=True)
        else:
            Path(self._path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path, uri=self._uri, timeout=30)
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=30000")
        if not self._uri:
            connection.execute("PRAGMA journal_mode=WAL")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS courses (
                    course_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT
                );
                CREATE TABLE IF NOT EXISTS knowledge_documents (
                    document_id TEXT PRIMARY KEY,
                    course_id TEXT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    UNIQUE(course_id, content_hash)
                );
                CREATE TABLE IF NOT EXISTS knowledge_chunks (
                    chunk_id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL REFERENCES knowledge_documents(document_id) ON DELETE CASCADE,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    UNIQUE(document_id, chunk_index)
                );
                CREATE TABLE IF NOT EXISTS knowledge_embeddings (
                    chunk_id TEXT PRIMARY KEY REFERENCES knowledge_chunks(chunk_id) ON DELETE CASCADE,
                    embedding_model TEXT NOT NULL,
                    embedding_version TEXT NOT NULL,
                    embedding_dimension INTEGER NOT NULL,
                    vector_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_chunks_fts USING fts5(
                    chunk_id UNINDEXED, course_id UNINDEXED, title, content
                );
                CREATE TABLE IF NOT EXISTS ai_notes (
                    note_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    markdown TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS knowledge_points (
                    point_id TEXT PRIMARY KEY,
                    note_id TEXT NOT NULL REFERENCES ai_notes(note_id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    explanation TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS qa_messages (
                    message_id TEXT PRIMARY KEY,
                    course_id TEXT,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS qa_citations (
                    message_id TEXT NOT NULL REFERENCES qa_messages(message_id) ON DELETE CASCADE,
                    chunk_id TEXT NOT NULL REFERENCES knowledge_chunks(chunk_id),
                    PRIMARY KEY(message_id, chunk_id)
                );
                """
            )

    def create_course(self, course: Course) -> Course:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO courses(course_id, title, description) VALUES (?, ?, ?) "
                "ON CONFLICT(course_id) DO UPDATE SET title = excluded.title, description = excluded.description",
                (course.course_id, course.title, course.description),
            )
        return course

    def add_document(self, document: KnowledgeDocument) -> KnowledgeDocument:
        content_hash = hashlib.sha256(document.content.encode()).hexdigest()
        words = document.content.split()
        chunks = [" ".join(words[index : index + 120]) for index in range(0, len(words), 120)]
        with self._connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO knowledge_documents(document_id, course_id, title, content, content_hash) VALUES (?, ?, ?, ?, ?)",
                (document.document_id, document.course_id, document.title, document.content, content_hash),
            )
            for index, content in enumerate(chunks):
                chunk_id = f"{document.document_id}-{index}"
                connection.execute(
                    "INSERT OR IGNORE INTO knowledge_chunks(chunk_id, document_id, chunk_index, content) VALUES (?, ?, ?, ?)",
                    (chunk_id, document.document_id, index, content),
                )
                connection.execute(
                    "INSERT OR REPLACE INTO knowledge_chunks_fts(chunk_id, course_id, title, content) VALUES (?, ?, ?, ?)",
                    (chunk_id, document.course_id, document.title, content),
                )
        return document

    def add_parsed_document(self, document: KnowledgeDocument, parsed: ParsedDocument) -> KnowledgeDocument:
        content = "\n\n".join(f"[{section.location}] {section.text}" for section in parsed.sections)
        return self.add_document(
            KnowledgeDocument(document.document_id, document.course_id, document.title, content)
        )

    def search(self, course_id: str, query: str, limit: int = 5) -> list[KnowledgeChunk]:
        terms = [term for term in query.replace("?", " ").replace('"', " ").split() if term]
        safe_query = " OR ".join(terms) or query
        with self._connect() as connection:
            try:
                rows = connection.execute(
                    "SELECT f.chunk_id, c.document_id, f.title, f.content "
                    "FROM knowledge_chunks_fts f JOIN knowledge_chunks c ON c.chunk_id = f.chunk_id "
                    "WHERE f.course_id = ? AND knowledge_chunks_fts MATCH ? LIMIT ?",
                    (course_id, safe_query, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = connection.execute(
                    "SELECT c.chunk_id, c.document_id, d.title, c.content "
                    "FROM knowledge_chunks c JOIN knowledge_documents d ON d.document_id = c.document_id "
                    "WHERE d.course_id = ? AND c.content LIKE ? LIMIT ?",
                    (course_id, f"%{query}%", limit),
                ).fetchall()
        return [KnowledgeChunk(chunk_id=row[0], document_id=row[1], title=row[2], content=row[3]) for row in rows]

    def list_chunks(self, course_id: str) -> list[KnowledgeChunk]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT c.chunk_id, c.document_id, d.title, c.content "
                "FROM knowledge_chunks c JOIN knowledge_documents d ON d.document_id = c.document_id "
                "WHERE d.course_id = ? ORDER BY c.document_id, c.chunk_index",
                (course_id,),
            ).fetchall()
        return [KnowledgeChunk(chunk_id=row[0], document_id=row[1], title=row[2], content=row[3]) for row in rows]

    def save_answer(self, course_id: str | None, question: str, answer: str, chunk_ids: list[str]) -> str:
        message_id = f"qa-{uuid4().hex}"
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO qa_messages(message_id, course_id, question, answer, created_at) "
                "VALUES (?, ?, ?, ?, datetime('now'))",
                (message_id, course_id, question, answer),
            )
            valid_chunk_ids = [row[0] for row in connection.execute(
                f"SELECT chunk_id FROM knowledge_chunks WHERE chunk_id IN ({','.join('?' for _ in chunk_ids)})",
                chunk_ids,
            ).fetchall()] if chunk_ids else []
            connection.executemany(
                "INSERT INTO qa_citations(message_id, chunk_id) VALUES (?, ?)",
                [(message_id, chunk_id) for chunk_id in valid_chunk_ids],
            )
        return message_id
