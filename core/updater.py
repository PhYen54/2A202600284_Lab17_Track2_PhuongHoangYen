import json
from openai import OpenAI

class MemoryUpdater:
    def __init__(self, memory_manager):
        self.client = OpenAI()
        self.mm = memory_manager # Nhận vào MemoryManager từ phần trước

    def process_update(self, user_input: str, assistant_response: str):
        """
        Quy trình xử lý cập nhật sau mỗi lượt chat.
        """
        # BƯỚC 1: TRÍCH XUẤT KEY FACTS (Dùng LLM)
        # Prompt yêu cầu LLM nhận diện sự thay đổi (Conflict Handling)
        extraction_prompt = f"""
        Nhiệm vụ: Trích xuất các sự thật (facts) từ câu nói của người dùng.
        Dữ liệu hiện tại: {self.mm.long_term.get_as_prompt()}
        
        Câu nói mới: "{user_input}"
        
        Yêu cầu:
        1. Nếu thông tin mới mâu thuẫn với thông tin cũ, hãy ưu tiên thông tin mới.
        2. Trả về JSON: {{"preferences": {{"key": "value"}}, "facts": ["fact 1"]}}
        """

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": extraction_prompt}],
            response_format={ "type": "json_object" }
        )
        updates = json.loads(response.choices[0].message.content)

        # BƯỚC 2: CẬP NHẬT LONG-TERM (Xử lý mâu thuẫn)
        # Nhờ cấu trúc Key-Value (Redis HSET/Dict), việc ghi đè key cũ 
        # bằng key mới chính là Conflict Handling tự động.
        if "preferences" in updates:
            for k, v in updates["preferences"].items():
                self.mm.long_term.update_preference(k, v)

        if "facts" in updates:
            for f in updates["facts"]:
                self.mm.long_term.add_fact(f)

        # BƯỚC 3: GHI EPISODIC MEMORY (Nhật ký trải nghiệm)
        # Chỉ ghi khi có một outcome rõ ràng (ví dụ: đã cập nhật thông tin thành công)
        event_desc = f"Người dùng cung cấp thông tin: {user_input}"
        outcome_desc = f"Đã cập nhật profile. Phản hồi: {assistant_response[:50]}..."
        
        self.mm.episodic.add_episode(event=event_desc, outcome=outcome_desc)

        return updates
    
