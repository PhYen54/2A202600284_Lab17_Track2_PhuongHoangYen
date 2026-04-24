from __future__ import annotations
import os
import json
from typing import Any, Optional
import redis
import fakeredis

def _connect(redis_url: str | None) -> redis.Redis:
    url = (redis_url or os.environ.get("REDIS_URL", "")).strip()
    if url:
        return redis.Redis.from_url(url, decode_responses=True)
    # Fallback về fakeredis nếu không có Redis thật
    return fakeredis.FakeStrictRedis(decode_responses=True)

class ProfileStore:
    """
    Long-term Memory: Lưu trữ profile có cấu trúc.
    - Hash: Dùng cho Preferences (language, style).
    - Set: Dùng cho Facts (biết Python, học ML).
    """

    def __init__(
        self,
        *,
        redis_url: str | None = None,
        hash_key: str = "lab17:user:prefs",
        set_key: str = "lab17:user:facts",
    ) -> None:
        self._r = _connect(redis_url)
        self._hash = hash_key
        self._set = set_key

    @staticmethod
    def _encode_value(value: Any) -> str:
        if value is None: return ""
        if isinstance(value, (list, dict)):
            return json.dumps(value, ensure_ascii=False)
        return str(value)

    # --- PHẦN HASH: LƯU PREFERENCES (Ghi đè nếu trùng key) ---
    def update_preference(self, key: str, value: Any) -> None:
        self._r.hset(self._hash, key, self._encode_value(value))

    def get_preference(self, key: str) -> Optional[str]:
        return self._r.hget(self._hash, key)

    # --- PHẦN SET: LƯU FACTS (Không trùng lặp) ---
    def add_fact(self, fact: str) -> None:
        """Lưu một sự thật mới (VD: 'Học tại UIT')"""
        self._r.sadd(self._set, fact)

    def get_facts(self) -> list[str]:
        """Lấy danh sách tất cả các facts"""
        return list(self._r.smembers(self._set))

    # --- PHẦN HỖ TRỢ AGENT ---
    def get_as_prompt(self) -> str:
        """
        Format toàn bộ dữ liệu thành chuỗi để nạp vào System Prompt.
        Đúng tinh thần: Trích xuất thông tin cô đọng.
        """
        prefs = self._r.hgetall(self._hash)
        facts = self.get_facts()
        
        prompt = "USER PROFILE SUMMARY:\n"
        if prefs:
            pref_str = ", ".join([f"{k}: {v}" for k, v in prefs.items()])
            prompt += f"- Preferences: {pref_str}\n"
        if facts:
            prompt += f"- Known Facts: {', '.join(facts)}\n"
        
        return prompt if (prefs or facts) else ""

    def clear(self) -> None:
        self._r.delete(self._hash)
        self._r.delete(self._set)
        
