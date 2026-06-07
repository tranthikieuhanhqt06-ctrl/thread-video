import argparse
import os
import sys
from dotenv import load_dotenv

from . import downloader, editor, voiceover

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
DEFAULT_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="createvideo - Tool làm video từ ảnh + nền YouTube")
    parser.add_argument("image_folder", help="Thư mục chứa ảnh (VD: A/video1)")
    parser.add_argument("--background", "-b", required=True, help="Từ khoá tìm video phong cảnh nền (VD: biển, núi rừng)")
    parser.add_argument("--music", "-m", help="Từ khoá tìm nhạc nền (bỏ qua nếu không muốn nhạc)")
    parser.add_argument("--duration", "-d", type=int, default=5, help="Thời gian mỗi ảnh (giây, mặc định: 5)")
    parser.add_argument("--output", "-o", help="Đường dẫn file đầu ra (mặc định: output/<tên_folder>.mp4)")
    parser.add_argument("--volume", type=float, default=0.3, help="Volume nhạc nền 0-1 (mặc định: 0.3)")
    parser.add_argument("--voice", action="store_true", help="Thêm voiceover từ OCR ảnh")
    return parser.parse_args(argv)


def main():
    args = parse_args()

    image_folder = args.image_folder
    if not os.path.isabs(image_folder):
        image_folder = os.path.join(PROJECT_ROOT, image_folder)

    if not os.path.isdir(image_folder):
        print(f"Lỗi: Không tìm thấy thư mục ảnh: {image_folder}")
        sys.exit(1)

    os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)

    if args.output:
        output_path = args.output
    else:
        folder_name = os.path.basename(os.path.normpath(image_folder))
        output_path = os.path.join(DEFAULT_OUTPUT_DIR, f"{folder_name}.mp4")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    try:
        print(f"Đang tải video nền với từ khoá: {args.background}")
        bg_video_path = downloader.download_video(args.background)
        print(f"Video nền: {bg_video_path}")

        music_path = None
        if args.music:
            print(f"Đang tải nhạc nền với từ khoá: {args.music}")
            music_path = downloader.download_audio(args.music)
            print(f"Nhạc nền: {music_path}")

        voiceover_clips = None
        if args.voice:
            v_dir = os.path.join(PROJECT_ROOT, "downloads", "voiceover")
            voiceover_clips = voiceover.create_voiceover(
                image_folder, v_dir, args.duration
            )

        editor.composite_video(
            image_folder=image_folder,
            background_video_path=bg_video_path,
            output_path=output_path,
            duration_per_image=args.duration,
            music_path=music_path,
            music_volume=args.volume,
            voiceover_clips=voiceover_clips,
        )

        print(f"\n✅ Video đã được tạo: {output_path}")

    except Exception as e:
        print(f"\n❌ Lỗi: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
