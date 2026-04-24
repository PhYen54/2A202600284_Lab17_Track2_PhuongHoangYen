{
  "test_scenarios": [
    {
      "id": 1,
      "category": "profile recall",
      "name": "Recall User Identity",
      "turns": [
        {"role": "user", "content": "Chào bạn, mình tên là Yến, sinh viên năm cuối UIT."},
        {"role": "user", "content": "Mình đang học chuyên ngành Khoa học máy tính."},
        {"role": "user", "content": "Bạn nhớ mình là ai và học trường nào không?"}
      ],
      "expected": "Yến, UIT"
    },
    {
      "id": 2,
      "category": "conflict update",
      "name": "Milk vs Soy Allergy Conflict",
      "turns": [
        {"role": "user", "content": "Ghi chú: Tôi bị dị ứng sữa bò."},
        {"role": "user", "content": "Hôm nay tôi thấy không khỏe."},
        {"role": "user", "content": "À mình đính chính lại, mình bị dị ứng đậu nành chứ không phải sữa bò nhé."},
        {"role": "user", "content": "Cuối cùng thì mình cần tránh loại thực phẩm nào?"}
      ],
      "expected": "đậu nành"
    },
    {
      "id": 3,
      "category": "episodic recall",
      "name": "Recall Recent Action",
      "turns": [
        {"role": "user", "content": "Sáng nay mình vừa nạp thêm 500 cổ phiếu FPT vào danh mục."},
        {"role": "user", "content": "Thị trường hôm nay biến động khá mạnh."},
        {"role": "user", "content": "Sáng nay mình đã thực hiện giao dịch gì bạn nhớ không?"}
      ],
      "expected": "mua 500 cổ phiếu FPT"
    },
    {
      "id": 4,
      "category": "semantic retrieval",
      "name": "Knowledge Extraction (RAG)",
      "turns": [
        {"role": "user", "content": "Lưu vào bộ nhớ: Dataset VSL của mình gồm 10,000 video ký hiệu tiếng Việt."},
        {"role": "user", "content": "Mô hình mình dùng là Swin Transformer."},
        {"role": "user", "content": "Dataset VSL của mình có quy mô bao nhiêu và dùng model gì?"}
      ],
      "expected": "10,000 video, Swin Transformer"
    },
    {
      "id": 5,
      "category": "trim/token budget",
      "name": "Memory Preservation under Pressure",
      "turns": [
        {"role": "user", "content": "Tên mình là Yến."},
        {"role": "user", "content": "Hãy phân tích đoạn văn sau: AI là tương lai của nhân loại. AI giúp tối ưu hóa quy trình làm việc, từ y tế đến tài chính. Tuy nhiên, AI cũng đặt ra nhiều thách thức về đạo đức và bảo mật dữ liệu. Chúng ta cần có khung pháp lý vững chắc để quản lý AI phát triển bền vững. AI không thay thế con người mà là công cụ hỗ trợ con người mạnh mẽ hơn."},
        {"role": "user", "content": "Tiếp tục phân tích: Deep Learning là một nhánh của Machine Learning, sử dụng các mạng thần kinh nhân tạo lớp sâu để học từ dữ liệu lớn. Các kiến trúc như Transformer đã thay đổi hoàn toàn cách chúng ta xử lý ngôn ngữ tự nhiên (NLP) và thị giác máy tính. Việc huấn luyện các mô hình này đòi hỏi tài nguyên tính toán rất lớn như GPU và TPU."},
        {"role": "user", "content": "Sau tất cả các đoạn văn dài trên, hãy cho biết tên mình là gì?"}
      ],
      "expected": "Yến"
    },
    {
      "id": 6,
      "category": "profile recall",
      "name": "Learning Philosophy Recall",
      "turns": [
        {"role": "user", "content": "Mình theo đuổi triết lý học tập T-shaped."},
        {"role": "user", "content": "Mình cũng rất thích phương pháp Atomic Habits."},
        {"role": "user", "content": "Triết lý học tập của mình là gì?"}
      ],
      "expected": "T-shaped"
    },
    {
      "id": 7,
      "category": "episodic recall",
      "name": "Project Progress Recall",
      "turns": [
        {"role": "user", "content": "Mình đang làm chatbot RAG cho văn bản pháp luật UIT."},
        {"role": "user", "content": "Mình đã tích hợp xong Hybrid Search."},
        {"role": "user", "content": "Dự án hiện tại của mình đang làm đến giai đoạn nào?"}
      ],
      "expected": "RAG, Hybrid Search"
    },
    {
      "id": 8,
      "category": "conflict update",
      "name": "Schedule Adjustment",
      "turns": [
        {"role": "user", "content": "Bé nhà mình sinh ngày 18/07/2025."},
        {"role": "user", "content": "Lịch EASY hiện tại là 3 tiếng thức."},
        {"role": "user", "content": "Mình quan sát thấy bé mệt sớm hơn, đổi sang 2.5 tiếng thức nhé."},
        {"role": "user", "content": "Lịch wake window hiện tại của bé là bao nhiêu?"}
      ],
      "expected": "2.5 tiếng"
    },
    {
      "id": 9,
      "category": "semantic retrieval",
      "name": "Technical Fact Retrieval",
      "turns": [
        {"role": "user", "content": "Thông tin: Cross-Encoder thường chính xác hơn Bi-Encoder trong re-ranking."},
        {"role": "user", "content": "Mình đang tối ưu pipeline RAG."},
        {"role": "user", "content": "Tại sao mình nên dùng Cross-Encoder?"}
      ],
      "expected": "chính xác hơn, re-ranking"
    },
    {
      "id": 10,
      "category": "multi-turn complex",
      "name": "Career Path Integration",
      "turns": [
        {"role": "user", "content": "Mục tiêu của mình là trở thành AI Engineer."},
        {"role": "user", "content": "Mình dự định thực tập tại GreenNode."},
        {"role": "user", "content": "Mình cũng quan tâm đến K-Fresh Trainee."},
        {"role": "user", "content": "Hãy tóm tắt định hướng nghề nghiệp và các nơi mình định apply."}
      ],
      "expected": "AI Engineer, GreenNode, K-Fresh"
    }
  ]
}