import yt_dlp
import os


class MyLogger:
    def debug(self, msg):
        pass  # ignore debug
    def warning(self, msg):
        pass  # ignore warning
    def error(self, msg):
        print("Erreur yt_dlp:", msg)


def download_audio(query: str, output_dir: str="dl") -> str:
    
    ydl_opts = {
        "format": "bestaudio/best",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "outtmpl": f"{output_dir}/%(id)s.%(ext)s",
        "logger": MyLogger(),
        "quiet": False,
        "nooverwrites": True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch1:{query}", download=False)
        if info and "entries" in info and len(info["entries"]) > 0:
            video_id = info["entries"][0]["id"]
            output_file = f"{output_dir}/{video_id}.mp3"
            
            if os.path.exists(output_file):
                return video_id
            
            ydl.download([info["entries"][0]["webpage_url"]])
            return video_id
        return ""
