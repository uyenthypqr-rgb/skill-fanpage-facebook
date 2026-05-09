---
name: auto-fanpage-check
description: Routine tự động — kiểm tra Google Sheet và đăng các bài đã đến giờ lên Facebook Fanpage. Được gọi bởi scheduled routine, không dùng thủ công.
---

# Routine: Auto Fanpage Check & Post

Đây là routine chạy tự động theo lịch (mỗi 15 phút). Không yêu cầu tương tác người dùng — tự xử lý toàn bộ.

---

## Bước 1 — Đọc cấu hình

Đọc file `fanpage-config.json` trong thư mục project.

Nếu file không tồn tại hoặc `schedules` rỗng → ghi log "Không có lịch đăng nào được cấu hình." và dừng.

Lọc các entry có `active: true`.

---

## Bước 2 — Với mỗi schedule entry, kiểm tra bài đến giờ

Lấy thời gian hiện tại theo timezone `Asia/Ho_Chi_Minh` (hoặc timezone trong config).

Dùng `mcp__claude_ai_Google_Drive__read_file_content` với `sheet_file_id` từ config để đọc Sheet.

Tìm các hàng thỏa mãn **tất cả** điều kiện:
1. Cột `thời gian đăng` có giá trị hợp lệ
2. Giá trị `thời gian đăng` <= thời điểm hiện tại
3. Cột `trạng thái` KHÔNG phải `đã đăng` / `posted` / `done` / `lỗi`

Nếu không có hàng nào → ghi log "Không có bài nào đến giờ đăng." và dừng.

---

## Bước 3 — Kiểm tra nội dung trước khi đăng

Với mỗi hàng tìm được, lấy dữ liệu trước:
- `message`: từ cột `nội dung` / `content` / `caption`
- `image_url`: từ cột `hình ảnh` / `image` / `photo_url` (nếu có)
- `link`: từ cột `link` / `url` (nếu có)

Chạy skill `auto-fanpage-checklist` với dữ liệu trên:
- Kết quả **BLOCK** → đánh dấu `trạng thái` = `lỗi-policy`, ghi log lý do, **bỏ qua hàng này** (không đăng).
- Kết quả **WARN** → ghi log cảnh báo nhưng **vẫn tiếp tục đăng** (routine không có người duyệt).
- Kết quả sạch → tiếp tục đăng bình thường.

---

## Bước 4 — Đăng từng bài

Với mỗi hàng đã qua checklist (không bị BLOCK):

1. Dữ liệu đã có từ Bước 3.

2. Gọi `facebook_post_to_page` từ `@supercorp/facebook-mcp`:
   - `page_id`: lấy từ config
   - `message`: nội dung bài
   - `link` (nếu có)
   - `published`: `true`

3. **Nếu thành công:**
   - Cập nhật cột `trạng thái` → `đã đăng`
   - Cập nhật cột `đã đăng lúc` → timestamp hiện tại (nếu cột tồn tại)
   - Ghi log: `✅ Đã đăng hàng [N] lên page [page_id] lúc [timestamp]`

4. **Nếu thất bại:**
   - Cập nhật cột `trạng thái` → `lỗi`
   - Ghi log: `❌ Lỗi đăng hàng [N]: [error_message]`
   - Tiếp tục với hàng tiếp theo (không dừng toàn bộ routine)

---

## Bước 5 — Ghi log tóm tắt

Sau khi xử lý tất cả hàng, in tóm tắt:
```
[auto-fanpage-check] Kết quả lúc [timestamp]:
- Đã đăng thành công: [N] bài
- Lỗi: [M] bài
- Bỏ qua (đã đăng rồi): [K] hàng
```

---

## Xử lý lỗi

- **Không đọc được Sheet**: Ghi log lỗi, không cập nhật `fanpage-config.json`, thử lại lần check tiếp theo
- **Facebook rate limit (429)**: Ghi log, đánh dấu `trạng thái` = `chờ retry`, thử lại lần check tiếp theo
- **Token hết hạn**: Ghi log cảnh báo "Facebook token hết hạn — cần chạy lại `/auto-fanpage` để xác thực lại"
- **Nội dung quá dài**: Tự cắt ngắn còn 63.200 ký tự, ghi log cảnh báo

---

## Lưu ý quan trọng

- Routine này **không hỏi người dùng** bất cứ điều gì — tự xử lý hoàn toàn
- Chỉ đăng bài đã đến hoặc quá giờ, KHÔNG đăng bài tương lai
- Nếu một bài bị lỗi liên tiếp 3 lần → đổi trạng thái thành `lỗi vĩnh viễn` và bỏ qua
