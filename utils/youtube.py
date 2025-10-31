import os
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

essential_extensions = {'.m4a', '.mp3', '.aac', '.wav', '.opus', '.webm'}


def _ydl_opts(out_dir: str) -> dict:
    """Build yt-dlp options with aggressive bypass settings."""
    browser = os.getenv('YTDLP_COOKIES_BROWSER')
    cookiefile = os.getenv('YTDLP_COOKIEFILE')

    opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(out_dir, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'm4a',
            'preferredquality': '192',
        }],
        'noplaylist': True,
        'quiet': False,  # Show output for debugging
        'no_warnings': False,
        'retries': 5,
        'fragment_retries': 5,
        'skip_unavailable_fragments': True,
        'ignoreerrors': False,
        'http_headers': {
            'User-Agent': DEFAULT_UA,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-us,en;q=0.5',
            'Sec-Fetch-Mode': 'navigate',
        },
        # Use multiple player clients to avoid bot detection
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'web', 'ios'],
                'player_skip': ['webpage', 'configs'],
                'skip': ['hls', 'dash'],
            }
        },
        # Additional bypass options
        'nocheckcertificate': True,
        'geo_bypass': True,
        'age_limit': None,
    }

    if cookiefile and os.path.exists(cookiefile):
        opts['cookiefile'] = cookiefile
        print(f"Using cookie file: {cookiefile}")
    elif browser:
        opts['cookiesfrombrowser'] = (browser, )
        print(f"Using cookies from browser: {browser}")

    return opts


def download_audio(url: str, out_dir: str) -> str:
    """
    Download audio from a YouTube URL with enhanced error handling and fallbacks.
    Returns path to downloaded file or raises an exception with a helpful message.
    """
    os.makedirs(out_dir, exist_ok=True)
    
    # Validate URL format
    if 'youtube.com' not in url and 'youtu.be' not in url:
        raise ValueError("Invalid YouTube URL. Please provide a valid YouTube video URL.")

    try:
        print(f"Attempting to download: {url}")
        
        # First try with standard options
        ydl_opts = _ydl_opts(out_dir)
        
        # Add more aggressive bypass options
        ydl_opts.update({
            'extract_flat': False,
            'force_generic_extractor': True,
            'nocheckcertificate': True,
            'ignoreerrors': True,
            'no_warnings': False,
            'quiet': False,
            'format': 'bestaudio/best',
            'extractor_retries': 3,
            'fragment_retries': 10,
            'retries': 10,
            'buffersize': 1024 * 1024 * 8,  # 8MiB buffer
            'http_chunk_size': 10485760,  # 10MB chunks
            'extractor_args': {
                'youtube': {
                    'skip': ['dash', 'hls'],
                    'player_client': ['android', 'web'],
                    'player_skip': ['js', 'configs', 'webpage']
                }
            }
        })
        
        with YoutubeDL(ydl_opts) as ydl:
            try:
                # First try to get video info without downloading
                info = ydl.extract_info(url, download=False)
                if not info:
                    raise DownloadError("Could not extract video information")
                    
                # Check for age/region restrictions
                if info.get('age_limit', 0) >= 18:
                    raise DownloadError("This video is age-restricted and cannot be downloaded")
                    
                if info.get('is_live'):
                    raise DownloadError("Live streams cannot be downloaded")
                
                # Now try to download
                print(f"Downloading: {info.get('title', 'video')}")
                ydl.download([url])
                
                # Try to find the downloaded file
                title = info.get('title', 'video')
                safe_title = "".join([c if c.isalnum() or c in ' -_' else '_' for c in title])
                
                # Look for the file with various extensions
                for ext in essential_extensions:
                    # Try with original title first
                    candidate = os.path.join(out_dir, f"{safe_title}.{ext}")
                    if os.path.exists(candidate):
                        return candidate
                    
                    # Try with sanitized filename
                    candidate = os.path.join(out_dir, f"{safe_title}{ext}")
                    if os.path.exists(candidate):
                        return candidate
                
                # If we get here, try to find any file that was downloaded
                for file in os.listdir(out_dir):
                    if any(file.endswith(ext) for ext in essential_extensions):
                        return os.path.join(out_dir, file)
                
                raise DownloadError("Downloaded file not found. The video may be restricted or unavailable.")
                
            except Exception as e:
                error_msg = str(e)
                print(f"Download failed: {error_msg}")
                
                # Provide specific error messages for common issues
                if 'age restricted' in error_msg.lower():
                    raise DownloadError("This video is age-restricted and cannot be downloaded")
                elif 'private' in error_msg.lower():
                    raise DownloadError("This is a private video. Please make it public or use a different video.")
                elif 'unavailable' in error_msg.lower():
                    raise DownloadError("This video is not available in your country or has been removed.")
                elif 'sign in to confirm' in error_msg.lower():
                    raise DownloadError("This video requires sign-in. Please use a public video or upload the file directly.")
                else:
                    raise DownloadError(f"Failed to download video: {error_msg}")
                "Re-export cookies from your browser or use file upload."
        
        raise RuntimeError(f"yt-dlp failed: {hint}") from e
    
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise RuntimeError(f"Download failed: {str(e)}. Try uploading the file manually.") from e

    # Last resort: pick newest file in output dir
    files = [os.path.join(out_dir, f) for f in os.listdir(out_dir) 
             if os.path.isfile(os.path.join(out_dir, f))]
    if files:
        files.sort(key=os.path.getmtime, reverse=True)
        print(f"Using newest file: {files[0]}")
        return files[0]
    
    raise FileNotFoundError('Audio file not found after download. Try uploading the file manually.')