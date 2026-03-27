# AI Text to Comic Generator

Script Python tự động chuyển đổi truyện chữ thành truyện tranh bằng cách sử dụng Pollinations AI (Text & Image API). Script sẽ đọc nội dung truyện, tự động chia cảnh và vẽ tranh minh họa cho từng cảnh.

## Tính năng
- Tự động tách đoạn văn bản dài thành các phân cảnh truyện.
- Tạo ảnh minh họa (comic style) cho từng cảnh với model AI.
- Hỗ trợ truyền Link Ảnh Bìa (Cover Image) làm tham chiếu tạo phong cách vẽ đồng nhất.
- Nối các cảnh và tạo ra file Markdown (`comic.md`) chèn sẵn hình ảnh hoàn chỉnh.

## Yêu cầu
- Python 3.7+

## Cài đặt
1. Clone repository này về máy.
2. Cài đặt các thư viện cần thiết:
   ```bash
   pip install -r requirements.txt
   ```
3. Tạo file `.env` tại thư mục root và thêm cấu hình API Key của bạn:
   ```env
   POLLINATIONS_API_KEY=your_api_key_here
   ```

## Cách sử dụng
1. Đảm bảo file mã nguồn đang nằm trong môi trường làm việc có file `story.txt`. Dán nội dung câu chuyện chữ của bạn vào đây. (Nếu bỏ qua bước này, script sẽ dùng một câu chuyện cổ tích mặc định).
2. Khởi chạy file code:
   ```bash
   python text_to_comic.py
   ```
3. Nó sẽ hỏi bạn một **đường link ảnh bìa**. Copy link ảnh rồi ấn Enter (hoặc Enter nếu muốn bỏ qua).
4. Check kết quả tại thư mục `comic_output`.

## Lưu ý (Git)
Thư mục xuất file (`comic_output`), file cấu hình môi trường chứa secret (`.env`) và văn bản tạm của bạn (`story.txt`) đã nằm trong danh sách `.gitignore`. Nên bạn cứ yên tâm Push Code mà không lo lộ API Key hay lộ truyện chưa xuất bản.
