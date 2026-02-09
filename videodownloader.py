import yt_dlp

def download_video(video_url):
    # Options for the downloader
    ydl_opts = {
        'format': 'best',  # Download the best available quality
        'outtmpl': '%(title)s.%(ext)s',  # Save file with the video title
        'noplaylist': True,  # Download only the single video, not playlists
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"Attempting to download from: {video_url}")
            ydl.download([video_url])
            print("Download complete.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Paste the URL you want to download here
    target_url = "https://www.virginzdiary.com/video/10766888/standing-wheelbarrow-this-position-is-not-for-the-weak-10766888"
    
    download_video(target_url)
