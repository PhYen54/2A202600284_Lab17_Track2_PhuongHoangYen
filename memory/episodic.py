from __future__ import annotations
import json
import threading
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Sử dụng lock để đảm bảo khi nhiều tiến trình cùng ghi vào file JSON không bị lỗi (race condition)
_lock = threading.Lock()

class EpisodicStore:
    """
    Bộ nhớ tình tiết (Episodic Memory).
    Lưu trữ nhật ký các sự kiện dưới dạng JSON append-only.
    Mỗi bản ghi bao gồm: timestamp, event, outcome.
    """

    def __init__(self, storage_path: str = "./data/episodes.json") -> None:
        self._path = Path(storage_path)
        # 1. Đảm bảo thư mục ./data/ tồn tại
        self._path.parent.mkdir(parents=True, exist_ok=True)
        
        # 2. Khởi tạo file nếu chưa có
        if not self._path.exists():
            self._path.write_text("[]", encoding="utf-8")

    def _read_all(self) -> list[dict[str, Any]]:
        """Đọc toàn bộ nhật ký từ file."""
        try:
            raw = self._path.read_text(encoding="utf-8").strip() or "[]"
            return json.loads(raw)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write_all(self, rows: list[dict[str, Any]]) -> None:
        """Ghi đè toàn bộ danh sách vào file."""
        self._path.write_text(
            json.dumps(rows, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add_episode(
        self,
        event: str,
        outcome: str = "",
        extra: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Lưu một 'tình tiết' mới vào nhật ký.
        """
        record: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "outcome": outcome,
        }
        
        # Thêm các trường mở rộng nếu có (ví dụ: task_id, model_used)
        if extra:
            record.update(extra)

        with _lock:
            episodes = self._read_all()
            episodes.append(record)
            self._write_all(episodes)
        
        return record

    def retrieve_recent(self, k: int = 5) -> list[dict[str, Any]]:
        """Lấy k tình tiết gần đây nhất."""
        with _lock:
            all_episodes = self._read_all()
            return all_episodes[-k:]

    def clear(self) -> None:
        """Xóa sạch nhật ký."""
        with _lock:
            self._path.write_text("[]", encoding="utf-8")

    @property
    def file_path(self) -> Path:
        return self._path