# RAG Web UI (Chatbot Retrieve Data from PDF)

Chào mừng bạn đến với **RAG Web UI** - Một dự án Chatbot tích hợp công nghệ RAG (Retrieval-Augmented Generation) để hỗ trợ người dùng truy xuất và hỏi đáp dựa trên dữ liệu từ các file PDF, HTML hoặc văn bản.

Dự án này được chia thành 2 phần chính:
- **[Backend](./Backend/)**: API xử lý chat, RAG, nhúng dữ liệu (LangChain, FastAPI).
- **[Frontend](./Frontend/)**: Giao diện người dùng web (Next.js, Tailwind CSS).

## ✨ Kiến trúc tổng quan

Mô hình RAG trong dự án này kết hợp giữa:
1. **Dense Retrieval (Similarity Search)**: Sử dụng các mô hình nhúng (Embedding Models) và Vector Database (ChromaDB) để tìm kiếm các đoạn văn bản có ý nghĩa gần nhất với câu hỏi.
2. **Sparse Retrieval (BM25 Search)**: Sử dụng thuật toán BM25 để tìm kiếm dựa trên từ khóa chính xác.
3. **Hybrid Search**: Kết hợp cả Dense và Sparse để trả về tập tài liệu tham khảo chính xác nhất thông qua Reciprocal Rank Fusion (RRF).

Sau khi truy xuất, hệ thống sẽ sử dụng **Large Language Model (LLM)** (thông qua OpenAI/LangChain) để tổng hợp câu trả lời dựa trên ngữ cảnh đã tìm được.

## 🚀 Tính năng nổi bật
- Giao diện chat hiện đại, hỗ trợ Markdown và Code Highlighting.
- Khả năng xử lý Streaming (trả lời mượt mà từng chữ như ChatGPT).
- Đọc và phân tách (chunking) file PDF/văn bản chuyên sâu.
- Kết hợp tìm kiếm vector (ChromaDB) và thuật toán từ khóa (BM25) để tối ưu độ chính xác.

## 📋 Yêu cầu hệ thống chung
- **Node.js**: 18.17+
- **Python**: 3.9+
- Có cài đặt **git** và công cụ quản lý package như `npm/yarn` và `pip/uv`.

## 🛠️ Hướng dẫn cài đặt và Chạy ứng dụng

Bạn cần chạy đồng thời cả **Backend** và **Frontend** để hệ thống có thể hoạt động hoàn chỉnh. Dưới đây là tóm tắt nhanh, vui lòng xem chi tiết ở từng thư mục:

### 1. Phía Backend (FastAPI + LangChain)
- Di chuyển vào thư mục backend: `cd backend`
- Cài đặt thư viện: `uv sync`
- Khởi tạo file biến môi trường: `copy .env.example .env` và điền `OPENAI_API_KEY`.
- Chạy server: `uv run app/main.py` (hoặc `uv run main.py`)

👉 **Chi tiết xem tại:** [backend/README.md](./Backend/README.md)

### 2. Phía Frontend (Next.js)
- Mở một Terminal khác và di chuyển vào thư mục frontend: `cd Frontend`
- Cài đặt thư viện: `npm install`
- Chạy ứng dụng: `npm run dev`

👉 **Chi tiết xem tại:** [Frontend/README.md](./Frontend/README.md)

