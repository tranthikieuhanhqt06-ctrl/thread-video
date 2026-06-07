import os
import time
import requests
from PIL import Image
import pytesseract
from moviepy import AudioFileClip
from . import commentary

LUCYLAB_API_URL = "https://api.lucylab.io/json-rpc"


def _get_credentials():
    api_key = os.environ.get("LUCYLAB_API_KEY", "").strip()
    voice_id = os.environ.get("LUCYLAB_VOICE_ID", "").strip()
    return api_key, voice_id


def extract_text(image_path):
    try:
        img = Image.open(image_path)
        img = img.convert("L")
        text = pytesseract.image_to_string(img, lang="vie+eng")
        text = text.strip()
        if text:
            return text
    except Exception:
        pass
    return None


def _lucylab_request(method, params):
    api_key, _ = _get_credentials()
    if not api_key:
        raise ValueError(
            "Thiếu LUCYLAB_API_KEY. "
            "Tạo file .env và dán key vào (xem hướng dẫn trong file .env)"
        )
    resp = requests.post(
        LUCYLAB_API_URL,
        json={"method": method, "input": params},
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"LucyLab API error: {data['error']}")
    return data["result"]


def _tts_one(text, voice_id):
    result = _lucylab_request("ttsLongText", {
        "text": text,
        "userVoiceId": voice_id,
        "speed": 1.0,
    })
    export_id = result["projectExportId"]

    for _ in range(60):
        status = _lucylab_request("getExportStatus", {
            "projectExportId": export_id,
        })
        state = status.get("state")
        if state == "completed":
            audio_url = status.get("url")
            if not audio_url:
                raise RuntimeError(f"LucyLab completed but no URL for {export_id}")
            r = requests.get(audio_url, timeout=120)
            r.raise_for_status()
            return r.content
        elif state == "failed":
            raise RuntimeError(f"LucyLab TTS failed for {export_id}")
        time.sleep(2)

    raise RuntimeError(f"LucyLab TTS timeout for {export_id}")


def text_to_speech_clips(texts, output_dir, duration_per_image):
    os.makedirs(output_dir, exist_ok=True)
    api_key, voice_id = _get_credentials()
    if not api_key:
        print("Cảnh báo: Chưa cấu hình LUCYLAB_API_KEY, bỏ qua voiceover")
        return []

    audio_clips = []
    for i, text in enumerate(texts):
        if not text.strip():
            continue
        wav_path = os.path.join(output_dir, f"voice_{i:03d}.wav")
        if not os.path.exists(wav_path):
            print(f"  Voice {i+1}/{len(texts)}: \"{text[:60]}{'...' if len(text) > 60 else ''}\"")
            try:
                audio_data = _tts_one(text, voice_id)
                with open(wav_path, "wb") as f:
                    f.write(audio_data)
                print(f"    -> OK")
            except Exception as e:
                print(f"    -> Lỗi: {e}")
                continue
        try:
            clip = AudioFileClip(wav_path)
            clip = clip.with_start(i * duration_per_image)
            audio_clips.append(clip)
        except Exception as e:
            print(f"    -> Lỗi đọc audio: {e}")
            continue

    return audio_clips


def create_voiceover(image_folder, output_dir, duration_per_image):
    image_files = sorted([
        os.path.join(image_folder, f) for f in os.listdir(image_folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))
    ])
    if not image_files:
        return []

    print("Đang OCR ảnh để lấy nội dung...")
    raw_texts = []
    for fp in image_files:
        t = extract_text(fp)
        raw_texts.append(t if t else "")

    print("Đang viết lời bình...")
    scripts = commentary.generate_commentary(raw_texts, image_files)
    for i, s in enumerate(scripts):
        print(f"  Ảnh {i+1}: {s[:90]}")
    print()

    print("Đang tạo giọng đọc (LucyLab)...")
    clips = text_to_speech_clips(scripts, output_dir, duration_per_image)
    print(f"  Đã tạo {len(clips)} đoạn voiceover")
    return clips
