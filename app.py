from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp, os, tempfile, glob

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "King Downloader backend is running"

@app.route("/info")
def info():
    url = request.args.get("url")
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
            data = ydl.extract_info(url, download=False)
        return jsonify({
            "title": data.get("title"),
            "thumbnail": data.get("thumbnail"),
            "uploader": data.get("uploader"),
            "duration": str(data.get("duration")) + " seconds"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/download")
def download():
    url = request.args.get("url")
    kind = request.args.get("type", "video")
    folder = tempfile.mkdtemp()
    options = {
        "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "format": "bestaudio/best" if kind == "audio" else "best[ext=mp4]/best",
    }
    if kind == "audio":
        options["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])
    files = glob.glob(folder + "/*")
    return send_file(files[0], as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))