# RAG Web UI - Backend

Đây là backend cho hệ thống RAG (Retrieval-Augmented Generation) Web UI, được xây dựng dựa trên **FastAPI** và **LangChain**.

## 🚀 Các tính năng chính
- Cung cấp API cho Chatbot với khả năng RAG.
- Tích hợp LangChain để xử lý bộ nhớ và truy xuất tài liệu.
- Hỗ trợ vector database (ChromaDB) và Sparse Retriever (BM25).
- Tích hợp công cụ parse HTML (BeautifulSoup4) để phân tích dữ liệu tham khảo web.

## 📋 Yêu cầu hệ thống
- Python 3.9+
- Pip (Python Package Installer) hoặc **uv** (Khuyên dùng để cài đặt cực nhanh)

## 🛠️ Hướng dẫn cài đặt

Bạn có thể cài đặt theo 2 cách (dùng `uv` hoặc `pip` truyền thống).

### Cách 1: Sử dụng `uv` (Khuyên dùng)
Nếu chưa có `uv`, hãy cài đặt theo [doc của uv](https://docs.astral.sh/uv/getting-started/installation/).
```bash
# Đồng bộ/cài đặt môi trường (Yêu cầu phải có cấu hình uv/pyproject tương ứng)
uv sync
```

### Cách 2: Sử dụng `pip` truyền thống
1. **Tạo môi trường ảo (Virtual Environment)**
   ```bash
   python -m venv .venv
   ```

2. **Kích hoạt môi trường**
   - Trên Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - Trên Linux/macOS:
     ```bash
     source .venv/bin/activate
     ```

3. **Cài đặt các thư viện phụ thuộc**
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Cấu hình biến môi trường

Copy file `.env.example` thành `.env`:
```bash
copy .env.example .env  # Trên Windows
cp .env.example .env    # Trên Linux/macOS
```

Sau đó, mở file `.env` và cấu hình các biến môi trường cần thiết, đặc biệt là `OPENAI_API_KEY`:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

## 🏃‍♂️ Chạy ứng dụng

Bạn có thể chạy server bằng một trong các lệnh sau (nhớ kích hoạt môi trường ảo trước):

**Cách 1 (uvicorn truyền thống):**
```bash
uvicorn main:app --reload --port 8000
```

**Cách 2 (Sử dụng uv):**
```bash
uv run main.py
```

Server sẽ khởi chạy tại: `http://localhost:8000`

*(Lưu ý: Nếu chạy trực tiếp file `main.py`, server sẽ mặc định chạy ở port 8001).*

## 🧪 Các API chính (Test nhanh)

### 1. Kiểm tra trạng thái server (Health Check)
- **Endpoint**: `GET http://localhost:8000/health`
- **Response**:
  ```json
  {
    "status": "ok"
  }
  ```

### 2. Chat API
- **Endpoint**: `POST http://localhost:8000/chat`
- **Body mẫu**:
  ```json
  {
    "message": "Xin chào, giới thiệu nhanh về LangChain"
  }
  ```
- **Response mẫu**:
  ```json
  {
    "answer": "LangChain là một framework giúp phát triển ứng dụng dựa trên các mô hình ngôn ngữ lớn (LLMs)..."
  }
  ```

---
*Tài liệu API chi tiết (Swagger UI) có thể truy cập tại: `http://localhost:8000/docs` khi server đang chạy.*
