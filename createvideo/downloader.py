import os
import yt_dlp

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "downloads")
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

BASE_OPTS = {
    "quiet": True,
    "no_warnings": True,
    "http_headers": {"User-Agent": USER_AGENT},
    "extractor_args": {"youtube": {"player_client": ["android"]}},
    "retries": 10,
    "fragment_retries": 10,
}


def _ensure_downloads():
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)


def search_youtube(query, max_results=1):
    ydl_opts = {
        **BASE_OPTS,
        "extract_flat": True,
    }
    search_query = f"ytsearch{max_results}:{query}"
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=False)
        entries = info.get("entries", [])
        return [{"title": e.get("title"), "url": f"https://youtube.com/watch?v={e.get('id')}", "id": e.get("id")} for e in entries if e]


def _resolve_filepath(info, ydl):
    dl_entries = info.get("requested_downloads", [])
    if dl_entries and dl_entries[0].get("filepath"):
        fp = dl_entries[0]["filepath"]
        if os.path.exists(fp):
            return fp
    fp = ydl.prepare_filename(info)
    if os.path.exists(fp):
        return fp
    base = os.path.splitext(fp)[0]
    for ext in [".mp4", ".mkv", ".webm", ".mp3"]:
        candidate = base + ext
        if os.path.exists(candidate):
            return candidate
    raise RuntimeError(f"Không tìm thấy file sau khi tải: {base}.*")


def download_video(keyword, output_template=None):
    _ensure_downloads()
    if output_template is None:
        output_template = os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s")

    results = search_youtube(keyword)
    if not results:
        raise RuntimeError(f"Không tìm thấy video nào cho từ khoá: {keyword}")

    url = results[0]["url"]
    print(f"Đang tải video: {results[0]['title']}")

    ydl_opts = {
        **BASE_OPTS,
        "outtmpl": output_template,
        "format": "best[height<=1080]",
        "merge_output_format": "mp4",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return _resolve_filepath(info, ydl)


def download_audio(keyword, output_template=None):
    _ensure_downloads()
    if output_template is None:
        output_template = os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s")

    results = search_youtube(keyword)
    if not results:
        raise RuntimeError(f"Không tìm thấy nhạc nào cho từ khoá: {keyword}")

    url = results[0]["url"]
    print(f"Đang tải nhạc: {results[0]['title']}")

    ydl_opts = {
        **BASE_OPTS,
        "outtmpl": output_template,
        "format": "bestaudio/best",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return _resolve_filepath(info, ydl)
