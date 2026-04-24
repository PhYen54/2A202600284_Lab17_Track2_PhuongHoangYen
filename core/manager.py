from typing import TypedDict, Annotated, List
import tiktoken
from memory.short_term import ShortTermMemory
from memory.long_term import ProfileStore
from memory.semantic import SemanticStore
from memory.episodic import EpisodicStore

# 1. Định nghĩa MemoryState (Theo yêu cầu chấm điểm)
class MemoryState(TypedDict):
    user_query: str
    messages: List[dict]         # Short-term messages
    profile_context: str         # Long-term (Redis/JSON)
    episodic_context: List[str]  # Nhật ký sự kiện
    semantic_context: List[str]  # Kiến thức ChromaDB
    final_prompt: str            # Prompt sau khi đã inject
    token_count: int

class MemoryManager:
    def __init__(self, token_limit=4000):
        # Khởi tạo các backend
        self.short_term = ShortTermMemory(window_size=5)
        self.long_term = ProfileStore()
        self.semantic = SemanticStore()
        self.episodic = EpisodicStore()
        
        self.token_limit = token_limit
        self.encoder = tiktoken.encoding_for_model("gpt-4o-mini")

    # 2. Node: retrieve_memory (Theo yêu cầu chấm điểm)
    def retrieve_memory(self, query: str) -> MemoryState:
        """
        Router gom memory từ nhiều backends vào state.
        """
        state: MemoryState = {
            "user_query": query,
            "messages": self.short_term.retrieve(),
            "profile_context": self.long_term.get_as_prompt(),
            "semantic_context": self.semantic.search(query, k=2),
            "episodic_context": [ep['event'] for ep in self.episodic.retrieve_recent(k=2)],
            "final_prompt": "",
            "token_count": 0
        }
        return state

    # 3. Prompt Injection Logic
    def inject_to_prompt(self, state: MemoryState) -> str:
        """
        Xây dựng Prompt với các section rõ ràng (Profile, Episodic, Semantic, Recent).
        """
        # Section rõ ràng giúp LLM không bị nhầm lẫn bối cảnh
        sections = [
            "--- SYSTEM INSTRUCTIONS ---",
            "You are a helpful AI Assistant with advanced memory systems.",
            
            "\n### USER PROFILE (Long-term)",
            state['profile_context'] if state['profile_context'] else "No profile data.",

            "\n### RELEVANT KNOWLEDGE (Semantic)",
            "\n".join(state['semantic_context']) if state['semantic_context'] else "No relevant knowledge found.",

            "\n### PAST EXPERIENCES (Episodic)",
            "\n".join(state['episodic_context']) if state['episodic_context'] else "No past relevant events.",

            "\n### RECENT CONVERSATION (Short-term)",
            # (Phần này thường được đưa vào mục messages của API gọi LLM)
            "Review the recent history above to maintain continuity."
        ]
        
        full_prompt = "\n".join(sections)
        
        # 4. Trim/Token Budget cơ bản (Yêu cầu 30 điểm)
        return self._trim_to_budget(full_prompt)

    def _trim_to_budget(self, text: str) -> str:
        tokens = self.encoder.encode(text)
        if len(tokens) > self.token_limit:
            print(f"⚠️ Warning: Trimming prompt from {len(tokens)} to {self.token_limit} tokens.")
            return self.encoder.decode(tokens[:self.token_limit])
        return text
    