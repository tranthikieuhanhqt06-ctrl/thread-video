import os
from PIL import Image, ImageFilter
import numpy as np
from moviepy import (
    VideoFileClip, ImageClip, CompositeVideoClip,
    AudioFileClip, CompositeAudioClip,
)
from moviepy.Effect import Effect
from moviepy.video.fx import FadeIn, FadeOut, Loop
from moviepy.audio.fx import MultiplyVolume

OUTPUT_WIDTH = 1080
OUTPUT_HEIGHT = 1920
BG_BLUR_RADIUS = 40
IMAGE_MARGIN_RATIO = 0.05
FADE_DURATION = 0.5


class GaussianBlur(Effect):
    def __init__(self, radius):
        self.radius = radius

    def apply(self, clip):
        def blur_frame(frame):
            img = Image.fromarray(frame)
            img = img.filter(ImageFilter.GaussianBlur(self.radius))
            return np.array(img)
        return clip.image_transform(blur_frame)


def _resize_to_fill(clip, target_w, target_h):
    scale = max(target_w / clip.w, target_h / clip.h)
    clip = clip.resized(width=int(clip.w * scale), height=int(clip.h * scale))
    x_center = clip.w / 2
    y_center = clip.h / 2
    clip = clip.cropped(x_center=x_center, y_center=y_center, width=target_w, height=target_h)
    return clip


def create_blurred_background(video_path, target_duration):
    clip = VideoFileClip(video_path)
    clip = _resize_to_fill(clip, OUTPUT_WIDTH, OUTPUT_HEIGHT)
    clip = clip.with_effects([GaussianBlur(BG_BLUR_RADIUS)])
    if clip.duration < target_duration:
        clip = clip.with_effects([Loop(duration=target_duration)])
    else:
        clip = clip.subclipped(0, target_duration)
    return clip


def make_image_clip(image_path, duration):
    img_clip = ImageClip(image_path, duration=duration)
    max_w = int(OUTPUT_WIDTH * (1 - 2 * IMAGE_MARGIN_RATIO))
    max_h = int(OUTPUT_HEIGHT * (1 - 2 * IMAGE_MARGIN_RATIO))
    scale = min(max_w / img_clip.w, max_h / img_clip.h)
    img_clip = img_clip.resized(width=int(img_clip.w * scale), height=int(img_clip.h * scale))
    img_clip = img_clip.with_position(("center", "center"))
    img_clip = img_clip.with_effects([FadeIn(FADE_DURATION), FadeOut(FADE_DURATION)])
    return img_clip


def composite_video(
    image_folder,
    background_video_path,
    output_path,
    duration_per_image=5,
    music_path=None,
    music_volume=0.3,
    voiceover_clips=None,
):
    image_files = sorted([
        os.path.join(image_folder, f) for f in os.listdir(image_folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))
    ])
    if not image_files:
        raise ValueError(f"Không tìm thấy ảnh nào trong {image_folder}")

    total_duration = len(image_files) * duration_per_image
    print(f"Tổng số ảnh: {len(image_files)}, thời lượng: {total_duration}s")

    print("Đang tạo background mờ...")
    bg_clip = create_blurred_background(background_video_path, total_duration)

    print("Đang xử lý ảnh...")
    image_clips = []
    for i, img_path in enumerate(image_files):
        clip = make_image_clip(img_path, duration_per_image)
        clip = clip.with_start(i * duration_per_image)
        image_clips.append(clip)
        print(f"  Ảnh {i+1}/{len(image_files)}: {os.path.basename(img_path)}")

    print("Đang ghép video...")
    video = CompositeVideoClip([bg_clip, *image_clips], size=(OUTPUT_WIDTH, OUTPUT_HEIGHT))

    audio_sources = []

    if voiceover_clips:
        print("Đang thêm voiceover...")
        audio_sources.extend(voiceover_clips)

    if music_path and os.path.exists(music_path):
        print("Đang thêm nhạc nền...")
        audio = AudioFileClip(music_path)
        if audio.duration < video.duration:
            audio = audio.with_effects([Loop(duration=video.duration)])
        else:
            audio = audio.subclipped(0, video.duration)
        audio = audio.with_effects([MultiplyVolume(music_volume)])
        audio_sources.append(audio)

    if audio_sources:
        video = video.with_audio(CompositeAudioClip(audio_sources))

    print(f"Đang render video... ({output_path})")
    try:
        video.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            fps=24,
            threads=4,
            preset="medium",
        )
    finally:
        video.close()
        bg_clip.close()
        for c in image_clips:
            c.close()

    print("Hoàn thành!")
    return output_path
