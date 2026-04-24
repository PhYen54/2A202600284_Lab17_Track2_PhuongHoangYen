from __future__ import annotations
import uuid
import os
from pathlib import Path
from typing import Any
from chromadb import PersistentClient
from chromadb.api.types import DefaultEmbeddingFunction

class SemanticStore:
    """
    Bộ nhớ ngữ nghĩa (Semantic Memory) sử dụng ChromaDB.
    - Lưu trữ bền vững tại ./data/chroma
    - Sử dụng mô hình ONNX miniLM mặc định (không tốn API Key).
    - Tìm kiếm theo độ tương đồng (Cosine Similarity).
    """

    def __init__(
        self,
        persist_path: str = "./data/chroma",
        collection_name: str = "semantic_memory",
    ) -> None:
        # 1. Thiết lập đường dẫn lưu trữ tại ./data/chroma
        self._path = Path(persist_path)
        self._path.mkdir(parents=True, exist_ok=True)
        
        # 2. Khởi tạo Persistent Client
        self._client = PersistentClient(path=str(self._path))
        
        # 3. Sử dụng hàm embedding mặc định của Chroma (chạy local)
        self._ef = DefaultEmbeddingFunction()
        
        # 4. Khởi tạo hoặc lấy collection hiện có
        self._coll = self._client.get_or_create_collection(
            name=collection_name,
            embedding_function=self._ef,
            metadata={"hnsw:space": "cosine"} # Sử dụng khoảng cách Cosine để so khớp ngữ nghĩa
        )
        self._name = collection_name

    def add_knowledge(self, text: str, metadata: dict[str, Any] | None = None) -> str:
        """
        Thêm một mẩu kiến thức vào bộ nhớ ngữ nghĩa.
        """
        uid = str(uuid.uuid4())
        self._coll.add(
            ids=[uid],
            documents=[text],
            metadatas=[metadata] if metadata else None
        )
        return uid

    def search(self, query: str, k: int = 2) -> list[str]:
        """
        Tìm kiếm top k thông tin liên quan nhất với câu hỏi.
        """
        results = self._coll.query(
            query_texts=[query],
            n_results=k,
            include=["documents"]
        )
        
        # Trích xuất danh sách các document trả về
        docs = results.get("documents", [[]])[0]
        return [d for d in docs if d]

    def clear(self) -> None:
        """Xóa sạch bộ nhớ kiến thức."""
        try:
            self._client.delete_collection(self._name)
            self._coll = self._client.get_or_create_collection(
                name=self._name,
                embedding_function=self._ef,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception:
            pass