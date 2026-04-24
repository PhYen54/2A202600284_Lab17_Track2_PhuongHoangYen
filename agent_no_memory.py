import os
from dotenv import load_dotenv
from openai import OpenAI

# Tải các biến môi trường từ file .env
load_dotenv()

class NoMemoryAgent:
    """
    Agent không có bộ nhớ.
    Mỗi yêu cầu gửi đi chỉ bao gồm System Prompt và câu hỏi hiện tại của người dùng.
    Dùng để làm baseline so sánh với các Agent có tích hợp Memory.
    """
    def __init__(self, system_prompt="You are a helpful assistant."):
        """
        Khởi tạo Agent với OpenAI Client và System Prompt.
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("Không tìm thấy OPENAI_API_KEY trong file .env")
            
        self.client = OpenAI(api_key=api_key)
        self.system_prompt = system_prompt
        self.model = "gpt-4o-mini"

    def chat(self, user_query):
        """
        Gửi yêu cầu tới OpenAI API mà KHÔNG kèm theo lịch sử hội thoại (Stateless).
        """
        # Khởi tạo danh sách tin nhắn mới hoàn toàn cho mỗi lần gọi
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_query}
        ]

        try:
            # Gọi API sử dụng model gpt-4o-mini
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ Lỗi hệ thống: {str(e)}"

# --- Demo để kiểm tra tính 'No Memory' ---
if __name__ == "__main__":
    # Khởi tạo Agent
    my_agent = NoMemoryAgent(
        system_prompt="Bạn là một trợ lý AI hỗ trợ sinh viên học lập trình."
    )

    print("--- Bắt đầu hội thoại (No Memory) ---")
    
    # Lượt 1
    user_input_1 = "Chào bạn, mình tên là Linh."
    print(f"\nUser: {user_input_1}")
    print(f"Agent: {my_agent.chat(user_input_1)}")

    # Lượt 2: Kiểm tra xem nó có nhớ tên 'Linh' không
    user_input_2 = "Mình vừa nói mình tên là gì nhỉ?"
    print(f"\nUser: {user_input_2}")
    print(f"Agent: {my_agent.chat(user_input_2)}")
