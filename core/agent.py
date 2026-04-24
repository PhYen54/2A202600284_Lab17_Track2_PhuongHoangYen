import os
from dotenv import load_dotenv
from openai import OpenAI

from core.manager import MemoryManager

# Tải biến môi trường ngay khi file được import
load_dotenv()

class AdvancedAgent:
    def __init__(self):
        # Lấy key từ môi trường
        api_key = os.getenv("OPENAI_API_KEY")
        
        # Kiểm tra xem có lấy được key không trước khi init
        if not api_key:
            raise ValueError("Huhu, không tìm thấy OPENAI_API_KEY. Bạn check lại file .env ở thư mục gốc nhé!")
            
        # Truyền api_key trực tiếp vào để tránh lỗi lặt vặt
        self.client = OpenAI(api_key=api_key)
        self.manager = MemoryManager()

    def run(self, user_input: str):
        # BƯỚC 1: RETRIEVE (Truy xuất từ 4 backends)
        state = self.manager.retrieve_memory(user_input)

        # BƯỚC 2: INJECT (Nạp vào Prompt)
        system_instruction = self.manager.inject_to_prompt(state)

        # BƯỚC 3: CHAT (Gọi LLM)
        messages = [{"role": "system", "content": system_instruction}]
        # Thêm short-term history vào messages list
        messages.extend(state['messages'])
        messages.append({"role": "user", "content": user_input})

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0
        )
        answer = response.choices[0].message.content

        # BƯỚC 4: UPDATE (Cập nhật ngược lại bộ nhớ - Quan trọng!)
        # Lưu vào Short-term
        self.manager.short_term.store("user", user_input)
        self.manager.short_term.store("assistant", answer)
        
        # (Optional) Gọi LLM Extract để cập nhật Long-term/Episodic ở đây
        
        return answer

if __name__ == "__main__":
    agent = AdvancedAgent()
    print(agent.run("Chào, mình là Yến sinh viên UIT nè!"))