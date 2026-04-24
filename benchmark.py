import json
import re
import os
from tqdm import tqdm
from dotenv import load_dotenv

# Import các Agent của bạn
# Đảm bảo cấu trúc thư mục của bạn đúng: core/agent.py và core/no_memory_agent.py
from core.agent import AdvancedAgent
from agent_no_memory import NoMemoryAgent
load_dotenv()

class BenchmarkRunner:
    # Cấu hình giá GPT-4o-mini (Cập nhật 2026)
    # Input: $0.15 / 1M tokens | Output: $0.60 / 1M tokens
    PRICE_IN_1M = 0.15
    PRICE_OUT_1M = 0.60

    def __init__(self, benchmark_file="./benchmark/BENCHMARK.md"):
        self.benchmark_file = benchmark_file
        self.scenarios = self._load_scenarios()
        
        # Khởi tạo 2 Agent để so sánh
        self.no_mem_agent = NoMemoryAgent()
        self.with_mem_agent = AdvancedAgent()

    def _load_scenarios(self):
        """Đọc dữ liệu JSON từ file Markdown."""
        if not os.path.exists(self.benchmark_file):
            raise FileNotFoundError(f"Không tìm thấy file {self.benchmark_file}")
            
        with open(self.benchmark_file, "r", encoding="utf-8") as f:
            content = f.read()
            # Tìm khối JSON trong file MD
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if not match:
                raise ValueError("Không tìm thấy cấu trúc JSON hợp lệ trong file MD.")
            return json.loads(match.group())["test_scenarios"]

    def estimate_metrics(self, text: str):
        """
        Ước lượng các chỉ số dựa trên character count và word count.
        Hệ số an toàn cho tiếng Việt: 3 ký tự ~ 1 token.
        """
        if not text:
            return 0, 0, 0
        char_count = len(text)
        word_count = len(text.split())
        token_est = char_count // 3  # Ước lượng token
        return char_count, word_count, token_est

    def run_scenario_with_memory(self, scenario):
        """
        Chạy Agent có bộ nhớ qua nhiều lượt.
        Tính toán tổng text nạp vào (Input) và text trả về (Output).
        """
        # 1. Reset toàn bộ các tầng bộ nhớ trước khi test kịch bản mới
        self.with_mem_agent.manager.short_term.clear()
        self.with_mem_agent.manager.long_term.clear()
        self.with_mem_agent.manager.episodic.clear()
        # self.with_mem_agent.manager.semantic.clear() # Tùy chọn xóa kiến thức nền

        total_input_text = ""
        total_output_text = ""
        final_response = ""

        # Duyệt qua từng lượt hội thoại
        for turn in scenario["turns"]:
            user_msg = turn["content"]
            # Trong thực tế, mỗi turn mới LLM phải đọc lại context cũ + prompt mới
            # Chúng ta ước lượng input text tích lũy
            total_input_text += user_msg + (final_response if final_response else "")
            
            # Gọi Agent xử lý
            final_response = self.with_mem_agent.run(user_msg)
            total_output_text += final_response

        return final_response, total_input_text, total_output_text

    def evaluate(self):
        print("\n" + "="*80)
        print(f"{'ID':<3} | {'Scenario Name':<25} | {'Status':<8} | {'Tokens':<8} | {'Cost ($)':<10}")
        print("-" * 80)

        results = []
        overall_stats = {"tokens": 0, "cost": 0.0, "pass": 0}

        for s in tqdm(self.scenarios, desc="Evaluating"):
            # 1. Chạy No-Memory (Chỉ lấy lượt cuối cùng làm câu hỏi đơn lẻ)
            last_query = s["turns"][-1]["content"]
            res_no_mem = self.no_mem_agent.chat(last_query)

            # 2. Chạy With-Memory (Chạy toàn bộ các lượt)
            res_with_mem, input_txt, output_txt = self.run_scenario_with_memory(s)

            # 3. Tính toán Token và Chi phí
            _, _, in_tokens = self.estimate_metrics(input_txt)
            _, _, out_tokens = self.estimate_metrics(output_txt)
            
            # Công thức tính Cost:
            # Cost = (In_Tokens * Price_In / 1M) + (Out_Tokens * Price_Out / 1M)
            scenario_cost = (in_tokens * self.PRICE_IN_1M / 1_000_000) + \
                            (out_tokens * self.PRICE_OUT_1M / 1_000_000)
            
            total_tokens = in_tokens + out_tokens
            
            # 4. Kiểm tra điều kiện Pass (Keyword matching)
            is_pass = any(word.lower() in res_with_mem.lower() for word in s["expected"].split(", "))
            status = "✅ Pass" if is_pass else "❌ Fail"

            # Lưu trữ kết quả
            if is_pass: overall_stats["pass"] += 1
            overall_stats["tokens"] += total_tokens
            overall_stats["cost"] += scenario_cost

            print(f"{s['id']:<3} | {s['name'][:25]:<25} | {status:<8} | {total_tokens:<8} | {scenario_cost:.8f}")

            results.append({
                "id": s["id"],
                "category": s["category"],
                "name": s["name"],
                "status": status,
                "tokens": total_tokens,
                "cost": f"{scenario_cost:.8f}",
                "no_mem_result": res_no_mem[:50] + "...",
                "with_mem_result": res_with_mem[:50] + "..."
            })

        self.print_final_report(overall_stats, results)
        return results

    def print_final_report(self, stats, results):
        print("\n" + "="*80)
        print("📊 TỔNG KẾT CHỈ SỐ BENCHMARK")
        print(f"- Tỷ lệ thành công: {stats['pass']}/{len(self.scenarios)} ({stats['pass']/len(self.scenarios)*100:.1f}%)")
        print(f"- Tổng Token tiêu thụ (ước tính): {stats['tokens']} tokens")
        print(f"- Tổng chi phí vận hành: ${stats['cost']:.6f}")
        print("="*80 + "\n")

if __name__ == "__main__":
    runner = BenchmarkRunner()
    runner.evaluate()