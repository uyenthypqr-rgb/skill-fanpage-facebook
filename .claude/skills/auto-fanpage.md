---
name: auto-fanpage
description: Đọc nội dung từ Google Drive (Doc/Sheet) và đăng/nhắc đăng lên Facebook — hỗ trợ Fanpage (tự động 100%), Profile cá nhân (chuẩn bị + nhắc), và Group (tự động nếu là Admin). Hỗ trợ đăng ngay và lên lịch theo cột "thời gian đăng".
---

# Skill: Auto Post Facebook (Page / Profile / Group)

Khi được gọi với `/auto-fanpage [target_url_hoặc_id]`, thực hiện tuần tự các bước sau.

---

## Bước 1 — Xác định loại tài khoản đích và lấy token

Lấy argument từ lệnh. Nếu không có, hỏi:
> "Nhập link hoặc ID Facebook muốn đăng lên (Fanpage, Profile cá nhân, hoặc Group):"

**Phân loại từ URL:**

| Pattern URL | Loại | Xử lý |
|---|---|---|
| `facebook.com/[slug]` (Page đã xác minh) | `page` | Tự động qua Graph API trực tiếp |
| `facebook.com/profile.php?id=` hoặc `facebook.com/[tên_người]` trỏ đến cá nhân | `profile` | Chuẩn bị content + nhắc thủ công |
| `facebook.com/groups/[id]` | `group` | Tự động qua Graph API nếu là Admin |

**Nếu không rõ loại** → hỏi:
> "Đây là Fanpage, tài khoản cá nhân, hay Group? (page/profile/group)"

Lưu `target_type` = `page` / `profile` / `group` cho các bước sau.

**Với `target_type = page`:** Đọc file `.env` trong thư mục project, duyệt qua các entry `PAGE_N_ID`, `PAGE_N_NAME` để tìm page khớp với target (so sánh ID hoặc tên). Lưu `PAGE_TOKEN` tương ứng. Nếu không tìm thấy → hiển thị danh sách các page có sẵn và hỏi user chọn.

---

## Bước 2 — Lấy link Google Drive

Hỏi người dùng:
> "Nhập link Google Drive (Doc hoặc Sheet) chứa nội dung cần đăng:"

Trích xuất `FILE_ID` từ URL (phần giữa `/d/` và dấu `/` tiếp theo):
- Google Docs: `https://docs.google.com/document/d/{FILE_ID}/...`
- Google Sheets: `https://docs.google.com/spreadsheets/d/{FILE_ID}/...`

---

## Bước 3 — Đọc nội dung từ Google Drive

Dùng `mcp__claude_ai_Google_Drive__read_file_content` với `file_id` đã trích xuất.

Xử lý lỗi:
- Không đọc được → hướng dẫn chia sẻ file với tài khoản Google đã kết nối.
- File trống → thông báo và dừng.

---

## Bước 4 — Phân tích nội dung và phát hiện lịch đăng

### 4A. Nếu là Google Doc
- Dùng toàn bộ text làm nội dung bài đăng
- Tìm pattern thời gian ở dòng đầu hoặc cuối: `[đăng lúc: YYYY-MM-DD HH:MM]`
- Nếu có → tách ra làm thời gian lên lịch, không đưa vào nội dung

### 4B. Nếu là Google Sheet — đọc cấu trúc cột

Tìm các cột (không phân biệt hoa thường, chấp nhận tiếng Việt lẫn tiếng Anh):

| Cột | Tên chấp nhận |
|---|---|
| Nội dung | `nội dung`, `content`, `message`, `caption` |
| Hình ảnh | `hình ảnh`, `image`, `photo_url`, `ảnh` |
| Link | `link`, `url` |
| Thời gian đăng | `thời gian đăng`, `scheduled_time`, `giờ đăng`, `lịch đăng`, `time` |
| Loại tài khoản | `loại tài khoản`, `account_type`, `target_type`, `loại` |
| Quyền riêng tư | `quyền riêng tư`, `privacy`, `đối tượng` |
| Trạng thái | `trạng thái`, `status`, `tình trạng` |

Nếu có cột `loại tài khoản`: giá trị trong cột đó override `target_type` đã xác định ở Bước 1 (mỗi hàng có thể đăng lên target khác nhau).

Nếu không rõ cột nào → liệt kê tên cột và hỏi người dùng ánh xạ.

**Phân loại hàng dữ liệu:**
- `thời gian đăng` trống hoặc "ngay" → **đăng ngay**
- `thời gian đăng` trong quá khứ/hiện tại → **đăng ngay**
- `thời gian đăng` trong tương lai → **lên lịch**
- `trạng thái` = `đã đăng` / `posted` / `done` → **bỏ qua**

---

## Bước 5 — Kiểm tra nội dung (Checklist)

Chạy skill `auto-fanpage-checklist` cho từng bài với:
- `message`, `image_url`, `link`, `content_type`, `post_time`
- `target_type`: `page` / `profile` / `group` — checklist sẽ điều chỉnh tiêu chí theo loại

**Xử lý kết quả:**
- **BLOCK** → dừng bài đó, hiển thị lý do, hỏi: "Sửa nội dung và thử lại không?"
- **WARN** → hiển thị cảnh báo, hỏi: "Tiếp tục với [N] cảnh báo, hay sửa trước?"
- Sạch → tự động tiếp tục

Nếu nhiều bài: chạy checklist tất cả, tóm tắt trước khi bắt đầu đăng.

---

## Bước 6 — Hiển thị preview và xác nhận

Với mỗi bài đã qua checklist, hiển thị preview:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 PREVIEW BÀI ĐĂNG
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 Loại      : [Fanpage / Profile cá nhân / Group]
 Đích      : [page_id / tên profile / group_id]
 Thời gian : [Ngay bây giờ / 2026-05-10 08:00]
 Quyền xem : [Công khai / Bạn bè / Chỉ mình tôi] (nếu profile)
─────────────────────────────────
 Nội dung  :
 [message đầy đủ]
─────────────────────────────────
 Ảnh  : [url hoặc (không có)]
 Link : [url hoặc (không có)]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Hỏi xác nhận: "Đăng/lên lịch bài này không? (có / không / sửa)"

---

## Bước 7 — Thực thi theo loại tài khoản

### 7A. Fanpage (`target_type = page`) — Tự động 100%

Gọi Facebook Graph API trực tiếp qua Bash:

**Đăng text + link:**
```bash
curl -s -X POST "https://graph.facebook.com/v23.0/{PAGE_ID}/feed" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"{message}\", \"link\": \"{link}\", \"access_token\": \"{PAGE_TOKEN}\"}"
```

**Đăng text + ảnh:**
```bash
curl -s -X POST "https://graph.facebook.com/v23.0/{PAGE_ID}/photos" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"{message}\", \"url\": \"{image_url}\", \"access_token\": \"{PAGE_TOKEN}\"}"
```

**Đăng text thuần:**
```bash
curl -s -X POST "https://graph.facebook.com/v23.0/{PAGE_ID}/feed" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"{message}\", \"access_token\": \"{PAGE_TOKEN}\"}"
```

Lấy `PAGE_ID` và `PAGE_TOKEN` từ `.env` đã xác định ở Bước 1.

Kiểm tra response JSON:
- Nếu có `"id"` → thành công → hiển thị: `✅ Đã đăng! Post ID: [id]`
- Nếu có `"error"` → hiển thị error message, kiểm tra:
  - `code 190` → token hết hạn, hướng dẫn lấy token mới qua Graph API Explorer
  - `code 200` → thiếu quyền `pages_manage_posts`
  - `code 368` → nội dung bị Facebook chặn (vi phạm policy)

Cập nhật cột `trạng thái` → `đã đăng`, cột `đã đăng lúc` → timestamp.

---

### 7B. Profile cá nhân (`target_type = profile`) — Semi-auto

**Lý do không tự động được:** Facebook đã chặn hoàn toàn API posting lên profile cá nhân từ 2018. Không có tool hợp lệ nào bypass được điều này.

**Thay vào đó**, skill thực hiện:

**1. Chuẩn bị nội dung sẵn sàng để paste:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 NỘI DUNG ĐÃ CHUẨN BỊ — SAO CHÉP VÀO FACEBOOK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[nội dung đầy đủ — đã tối ưu format, emoji, hashtag]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Link ảnh (nếu có): [image_url]
Đăng với chế độ : [Công khai / Bạn bè] (theo cột quyền riêng tư)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**2. Nếu là đăng ngay:**
- Hiển thị nội dung trên
- Hướng dẫn: "Mở facebook.com/[profile_id] → Tạo bài viết → Dán nội dung trên"
- Hỏi sau khi đăng xong: "Bạn đã đăng xong chưa? (có/không)" → cập nhật trạng thái

**3. Nếu là lên lịch:**
- Lưu vào `fanpage-config.json` với `target_type: "profile"`
- Tạo routine qua `/schedule` để gửi **push notification nhắc nhở** đúng giờ (xem Bước 9)
- Notification sẽ chứa nội dung sẵn sàng copy

---

### 7C. Facebook Group (`target_type = group`) — Tự động nếu là Admin

Gọi trực tiếp qua Bash (cần User Access Token có scope `publish_to_groups`):

```bash
curl -s -X POST "https://graph.facebook.com/v23.0/{GROUP_ID}/feed" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"{message}\", \"link\": \"{link}\", \"access_token\": \"{USER_TOKEN}\"}"
```

Lấy `USER_TOKEN` từ `.env` (biến `FACEBOOK_USER_TOKEN` nếu có). Nếu chưa có → chuyển sang chế độ semi-auto như Profile (Bước 7B).

---

## Bước 8 — Lưu cấu hình lịch vào `fanpage-config.json`

Đọc file `fanpage-config.json` (tạo mới nếu chưa có), ghi/cập nhật entry:

```json
{
  "schedules": [
    {
      "target_id": "[page_id / profile_id / group_id]",
      "target_type": "page | profile | group",
      "sheet_file_id": "[file_id]",
      "sheet_url": "[full_url]",
      "check_interval_minutes": 15,
      "timezone": "Asia/Ho_Chi_Minh",
      "notify_profile": true,
      "created_at": "[ISO timestamp]",
      "active": true
    }
  ]
}
```

Nếu đã có entry với cùng `target_id` + `sheet_file_id` → cập nhật, không tạo mới.

---

## Bước 9 — Kích hoạt routine tự động với `/schedule`

Dùng skill `/schedule` để tạo routine:
- **Tên**: `fb-auto-[target_type]-[target_id]`
- **Cron**: `*/15 * * * *` (check mỗi 15 phút)
- **Prompt**:
  - Với `page` / `group`: `"Chạy /auto-fanpage-check, đọc fanpage-config.json, đăng bài đến giờ từ Sheet [sheet_url] lên [target_type] [target_id]"`
  - Với `profile`: `"Chạy /auto-fanpage-check, đọc fanpage-config.json, gửi push notification nhắc đăng bài đến giờ từ Sheet [sheet_url] lên profile [target_id]"`

Hiển thị xác nhận:
```
✅ Đã lên lịch tự động!
⏰ Routine : fb-auto-[type]-[id]
🔁 Check   : mỗi 15 phút
📋 Sheet   : [sheet_url]
📌 Đích    : [type] — [target_id]
[Fanpage/Group: tự đăng] [Profile: gửi nhắc nhở đúng giờ]
```

---

## Xử lý lỗi chung

- **Token hết hạn (code 190)**: "Token đã hết hạn. Vào developers.facebook.com/tools/explorer → chọn fanpage-poster-v2 → Generate Access Token → gọi /me/accounts → copy token mới → cập nhật .env"
- **Lỗi xác thực Facebook**: Kiểm tra token trong `.env` còn hiệu lực không bằng cách gọi `curl "https://graph.facebook.com/me?access_token={TOKEN}"`
- **Lỗi quyền Drive**: Hướng dẫn chia sẻ file
- **Nội dung > 63.206 ký tự**: Tự động cắt, thông báo
- **Rate limit**: Thông báo, thử lại sau 1 giờ
- **Thời gian sai định dạng**: Liệt kê hàng lỗi, yêu cầu sửa
