class ShortTermMemory:
    """
    Interface cho Short-term Memory (Working Memory).
    Sử dụng kỹ thuật Sliding Window để giới hạn số lượng tin nhắn gần nhất.
    """
    def __init__(self, window_size=5):
        """
        Args:
            window_size (int): Số lượt hội thoại (cặp User-AI) tối đa được giữ lại.
        """
        self.window_size = window_size
        self.history = []  # Lưu list các dict: {"role": "user/assistant", "content": "..."}

    def store(self, role: str, content: str):
        """
        Lưu tin nhắn mới vào bộ nhớ.
        """
        self.history.append({"role": role, "content": content})
        self._apply_sliding_window()

    def retrieve(self) -> list:
        """
        Lấy toàn bộ ngữ cảnh hiện tại trong window.
        """
        return self.history

    def _apply_sliding_window(self):
        """
        Logic thực hiện 'trượt' cửa sổ. 
        Nếu vượt quá window_size * 2 (vì 1 lượt = 2 tin nhắn), xóa tin cũ nhất.
        """
        max_messages = self.window_size * 2
        while len(self.history) > max_messages:
            self.history.pop(0)

    def clear(self):
        """Xóa sạch bộ nhớ (Dùng khi reset benchmark)."""
        self.history = []

    def get_total_messages(self):
        return len(self.history)
    