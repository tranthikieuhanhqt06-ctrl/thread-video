# createvideo - Skill làm video từ ảnh

## Cấu trúc project
```
/Users/kieuhanh/Desktop/createvideo/
├── createvideo/          # Python package
│   ├── main.py           # CLI entrypoint (chạy: python -m createvideo.main ...)
│   ├── downloader.py     # Tải video/nhạc từ YouTube bằng yt-dlp
│   ├── editor.py         # Ghép ảnh + nền mờ + nhạc bằng moviepy
│   ├── voiceover.py      # OCR ảnh → commentary → LucyLab TTS
│   └── commentary.py     # Tự sinh lời bình Gen Z từ OCR
├── A/                    # Thư mục chứa ảnh đầu vào
│   └── <tên_video>/      # Mỗi thư mục con = 1 video (chị tự bỏ ảnh vào)
├── output/               # Video thành phẩm
├── downloads/            # Cache YouTube
└── .env                  # API keys (LUCYLAB_API_KEY, LUCYLAB_VOICE_ID)
```

## Cách nhận lệnh từ chị

Khi chị chat, parse các lệnh sau (tiếng Việt, linh hoạt):

### Lệnh làm video
```
làm video từ A/<tên_thư_mục>, background <từ_khoá>, <số>s/ảnh, nhạc <từ_khoá_nhạc>
```

**Tham số:**
- `A/<tên_thư_mục>` - thư mục chứa ảnh (bắt buộc)
- `background <từ_khoá>` - từ khoá tìm video phong cảnh (bắt buộc)
- `<số>s/ảnh`, `<số>s mỗi ảnh`, `thời lượng <số>s` - thời gian mỗi ảnh (mặc định: 5s)
- `nhạc <từ_khoá>`, `có nhạc <từ_khoá>` - thêm nhạc nền (không bắt buộc)
- `không nhạc` - bỏ qua nhạc
- `có voice`, `thêm giọng đọc`, `đọc nội dung` - thêm voiceover từ OCR ảnh

### Ví dụ lệnh
| Chị nói | Hành động |
|---|---|
| "làm video từ A/video1, background biển, 5s/ảnh, nhạc ballad" | `python -m createvideo.main A/video1 -b biển -d 5 -m ballad` |
| "làm video A/video2, background núi rừng, không nhạc" | `python -m createvideo.main A/video2 -b "núi rừng"` |
| "làm video từ A/video3, background sông nước, 7s/ảnh, nhạc remix" | `python -m createvideo.main A/video3 -b "sông nước" -d 7 -m remix` |
| "làm video A/video4, background biển, có voice" | `python -m createvideo.main A/video4 -b biển --voice` |

### Lệnh kiểm tra
- "kiểm tra thư mục A" → `ls A/` để xem các thư mục con
- "kiểm tra output" → `ls output/`
- "xem ảnh trong A/<tên>" → `ls A/<tên>/`
- "giúp" → hiển thị hướng dẫn này

## Xử lý lỗi
- Nếu không tìm thấy thư mục ảnh: báo lỗi và list các thư mục có sẵn trong `A/`
- Nếu không tìm thấy video/nhạc trên YouTube: thử từ khoá khác hoặc báo chị
- Nếu thiếu tham số background: yêu cầu chị cung cấp

## Chạy tool
Luôn chạy từ thư mục `/Users/kieuhanh/Desktop/createvideo/`:
```bash
python -m createvideo.main <args>
```

## Lưu ý
- Không được tự ý xoá/sửa ảnh trong thư mục A/
- Sau khi render xong, báo chị: "✅ Video đã được tạo: output/<tên>.mp4"
- Nếu có lỗi, báo lỗi rõ ràng (tiếng Việt) và gợi ý cách sửa
