from core.agent import AdvancedAgent
from core.updater import MemoryUpdater
import os
from dotenv import load_dotenv

load_dotenv()

def start_chat():
    # 1. Khởi tạo Agent (đã bao gồm MemoryManager bên trong)
    agent = AdvancedAgent()
    
    # 2. Khởi tạo Updater và gắn vào Agent
    # Lưu ý: Đảm bảo trong agent.py bạn đã có biến self.manager
    updater = MemoryUpdater(agent.manager)

    print("=== 🤖 AI AGENT WITH MULTI-LEVEL MEMORY IS READY ===")
    print("(Nhập 'quit' hoặc 'exit' để dừng, 'clear' để xóa bộ nhớ)\n")

    while True:
        user_input = input("👤 You: ")
        
        if user_input.lower() in ['quit', 'exit']:
            break
        
        if user_input.lower() == 'clear':
            agent.manager.short_term.clear()
            agent.manager.long_term.clear()
            agent.manager.episodic.clear()
            agent.manager.semantic.clear()
            print("🧹 Đã xóa sạch các tầng bộ nhớ.")
            continue

        # BƯỚC 1: AGENT TRẢ LỜI (Dựa trên bộ nhớ hiện tại)
        response = agent.run(user_input)
        print(f"🤖 Agent: {response}")

        # BƯỚC 2: UPDATER CẬP NHẬT BỘ NHỚ (Chạy sau khi đã trả lời)
        # Đây là lúc Fact Extraction và Conflict Handling diễn ra
        print("\n[Hệ thống đang trích xuất thông tin...]")
        updates = updater.process_update(user_input, response)
        
        # In ra để bạn dễ debug cho Lab
        if updates.get('preferences') or updates.get('facts'):
            print(f"✨ New Memory: {updates}")
        print("-" * 30)

if __name__ == "__main__":
    start_chat()