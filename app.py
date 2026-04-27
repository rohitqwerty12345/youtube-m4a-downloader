import os
import re
import uuid
import shutil
import tempfile
from pathlib import Path

import streamlit as st
import yt_dlp


st.set_page_config(
    page_title="Authorized YouTube M4A Downloader",
    page_icon="audio",
    layout="centered"
)


def clean_filename(title):
    title = title.strip()
    title = re.sub(r'[<>:"/\\|?*]', "", title)
    title = re.sub(r"\s+", " ", title)
    title = title[:120]
    return title or "audio"


def is_valid_url(url):
    url = url.strip()
    return url.startswith("http://") or url.startswith("https://")


def download_m4a(video_url):
    """
    Downloads audio in M4A format only.
    No MP3 conversion.
    This is much faster.
    """

    temp_dir = tempfile.mkdtemp()
    unique_id = str(uuid.uuid4())

    output_template = os.path.join(temp_dir, f"{unique_id}.%(ext)s")

    ydl_opts = {
        "format": "ba[ext=m4a]/ba/best[ext=m4a]",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "retries": 3,
        "fragment_retries": 3,
        "socket_timeout": 30,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)

        video_title = info.get("title", "audio")
        safe_title = clean_filename(video_title)

        m4a_files = list(Path(temp_dir).glob("*.m4a"))

        if not m4a_files:
            all_files = list(Path(temp_dir).glob("*.*"))
            if not all_files:
                raise FileNotFoundError("Audio file was not created.")
            audio_path = all_files[0]
        else:
            audio_path = m4a_files[0]

        with open(audio_path, "rb") as file:
            audio_bytes = file.read()

        filename = f"{safe_title}.m4a"

        return audio_bytes, filename, video_title

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


st.title("Authorized YouTube M4A Downloader")

st.write(
    "This tool downloads audio from permitted YouTube videos in M4A format. "
    "It does not convert to MP3, so it is much faster."
)

st.warning(
    "Use this only for videos you own, your own lectures/interviews, public-domain content, "
    "or content where you have explicit permission. Do not use this for copyrighted music, "
    "paid content, private videos, members-only videos, or content you do not have permission to download."
)

video_url = st.text_input(
    "Paste YouTube video link:",
    placeholder="https://www.youtube.com/watch?v=..."
)

permission_confirmed = st.checkbox(
    "I confirm that I own this content or have permission to download it."
)

download_button_clicked = st.button("Download M4A")

if download_button_clicked:
    if not video_url.strip():
        st.error("Please paste a YouTube video link.")

    elif not is_valid_url(video_url):
        st.error("Please enter a valid URL starting with http:// or https://")

    elif not permission_confirmed:
        st.error("Please confirm that you have permission to download this content.")

    else:
        with st.spinner("Downloading M4A audio. Please wait..."):
            try:
                audio_data, filename, video_title = download_m4a(video_url.strip())

                st.success("M4A download is ready.")

                st.write("Video title:")
                st.write(video_title)

                st.download_button(
                    label="Download M4A File",
                    data=audio_data,
                    file_name=filename,
                    mime="audio/mp4"
                )

            except Exception as error:
                st.error("Download failed.")
                st.write("Error details:")
                st.code(str(error))