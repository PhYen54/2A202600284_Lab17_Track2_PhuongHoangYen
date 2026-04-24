# BÁO CÁO KẾT QUẢ LAB 17
## Họ tên: Phương Hoàng Yến
## MSSV: 2A202600284

## 1. Full Memory Stack 
Hệ thống được triển khai với đầy đủ 4 tầng bộ nhớ riêng biệt, mỗi loại có interface và backend quản lý cụ thể:

| Loại memory | Backend triển khai | Vai trò & Interface
--------------------------------------------------------
| Short-term  | Sliding Window     | Lưu trữ hội thoại tạm thời (5 lượt gần nhất) để duy trì mạch ngữ cảnh. |
| Long-term profile | JSON | Lưu trữ thông tin cá nhân bền vững (tên, sở thích, dị ứng) dưới dạng Key-Value |
| Episodic | JSON list | Lưu trữ nhật ký trải nghiệm (Event/Outcome) giúp Agent nhớ lại các hành động trong quá khứ.|
| Semantic | ChromaDB | Lưu trữ kiến thức chuyên môn (RAG) và truy xuất theo độ tương đồng ngữ nghĩa (Cosine) |

## 2. Benchmark Analysis

| ID | Scenario Name | Nhóm Test | No-memory Result | With-memory Result | Pass? |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 1 | Recall User Identity | **Profile Recall** | "Tôi không biết bạn là ai." | "Bạn là Yến, sinh viên UIT." | ✅ Pass |
| 2 | Milk vs Soy Conflict | **Conflict Update** | "Bạn chưa nói mình dị ứng gì." | "Dị ứng đậu nành (đã cập nhật)." | ✅ Pass |
| 3 | Recall Recent Action | **Episodic Recall** | "Tôi không có lịch sử trò chuyện." | "Tôi không nhớ rõ giao dịch đó." | ❌ Fail |
| 4 | Knowledge (VSL) | **Semantic Retrieval** | "Dataset VSL là gì?" | "10,000 video, Swin Transformer." | ✅ Pass |
| 5 | Memory under Pressure | **Trim/Token Budget** | (Quên tên do prompt quá dài) | "Tên bạn vẫn là Yến." | ✅ Pass |
| 6 | Learning Philosophy | **Profile Recall** | "Tôi không rõ triết lý của bạn." | "Triết lý T-shaped." | ✅ Pass |
| 7 | Project Progress | **Episodic Recall** | "Bạn đang làm dự án nào?" | "Đã xong Hybrid Search (RAG)." | ✅ Pass |
| 8 | Schedule Adjustment | **Conflict Update** | "Lịch EASY mặc định là 3h." | "2.5 tiếng (theo yêu cầu mới)." | ✅ Pass |
| 9 | Technical Fact | **Semantic Retrieval** | "Cross-Encoder là một khái niệm..." | "Nên dùng vì chính xác hơn." | ✅ Pass |
| 10 | Career Path Integration | **Multi-turn Complex** | (Trả lời rời rạc từng ý) | "AI Engineer (GreenNode, K-Fresh)" | ✅ Pass |

---

### TỔNG KẾT CHỈ SỐ BENCHMARK
- Tỷ lệ thành công: 9/10 (90.0%)
- Tổng Token tiêu thụ (ước tính): 11562 tokens

## 3. Reflection
### 3.1. Rủi ro bảo mật (Privacy Risks)
**Rủi ro PII:** Việc lưu trữ thông tin nhạy cảm (dị ứng, ngày sinh của con) vào file JSON thô tiềm ẩn nguy cơ rò rỉ nếu không được mã hóa.

**Memory nhạy cảm nhất:** Episodic Memory là nhạy cảm nhất vì nó chứa lịch sử hành vi chi tiết của người dùng theo thời gian.

### 3.2. Quản lý dữ liệu & Giới hạn kỹ thuật
**Quản lý:** Hệ thống hỗ trợ hàm .clear() để thực hiện quyền được xóa dữ liệu (Deletion). Cần áp dụng TTL (Time-To-Live) cho Episodic Memory để tự động hủy dữ liệu cũ.

**Limitation:** Hệ thống có thể gặp lỗi "Lạc trong ngữ cảnh" (Lost in the middle) nếu nạp quá nhiều thông tin từ cả 4 tầng vào một Prompt duy nhất khi scale hệ thống.