# RAG Web UI - Frontend

Đây là giao diện người dùng (Frontend) cho ứng dụng RAG Web UI, được phát triển bằng **Next.js** (App Router), **Tailwind CSS**, và **shadcn/ui**.

## 🚀 Công nghệ sử dụng
- **Framework**: Next.js 14 (App Router)
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui, Radix UI
- **Icons**: Lucide React
- **Markdown & Code Highlighting**: React Markdown, Syntax Highlighter
- **AI Integration**: Vercel AI SDK (`ai` package)

## 📋 Yêu cầu hệ thống
- Node.js 18.17+
- npm, yarn, pnpm, hoặc bun

## 🛠️ Hướng dẫn cài đặt

1. **Cài đặt các dependencies**
   Di chuyển vào thư mục `Frontend` (nếu bạn đang ở thư mục gốc) và chạy lệnh cài đặt:
   ```bash
   npm install
   # hoặc
   yarn install
   # hoặc
   pnpm install
   ```

2. **Cấu hình biến môi trường (Nếu có)**
   Đảm bảo bạn đã trỏ API URL về API của Backend. Bạn có thể tạo file `.env.local` ở thư mục chứa project frontend để khai báo các biến môi trường tuỳ chỉnh (ví dụ `NEXT_PUBLIC_API_URL=http://localhost:8000`).

## 🏃‍♂️ Chạy ứng dụng (Development)

Khởi động development server:
```bash
npm run dev
# hoặc
yarn dev
# hoặc
pnpm dev
```

Mở trình duyệt và truy cập [http://localhost:3000](http://localhost:3000) để xem ứng dụng. Trang sẽ tự động reload khi bạn thay đổi code. 

## 📖 Cấu trúc dự án
- `src/app/`: Chứa các routes và layout của Next.js (App Router).
- `components/`: Nơi chứa các UI component dùng chung (`shadcn/ui`, v.v.).
- `public/`: Chứa các tài nguyên tĩnh như hình ảnh, fonts, v.v.

---
Để tìm hiểu thêm về Next.js, hãy truy cập [Tài liệu Next.js](https://nextjs.org/docs).
