import os
import uuid
import subprocess
from flask import Flask, render_template, request, send_file, after_this_request

app = Flask(__name__)
DOWNLOAD_FOLDER = 'downloads'
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cut', methods=['POST'])
def cut_media():
    url = request.form.get('url')
    start_time = request.form.get('start')
    end_time = request.form.get('end')
    fmt = request.form.get('format')

    if not url or not start_time or not end_time:
        return "Data tidak lengkap!", 400

    file_id = str(uuid.uuid4())
    time_range = f"*{start_time}-{end_time}"
    output_template = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.%(ext)s")

    cmd = [
        'yt-dlp',
        '--download-sections', time_range,
        '--force-keyframes-at-cuts',
        '-o', output_template,
        url
    ]

    if fmt == 'mp3':
        cmd.extend(['-x', '--audio-format', 'mp3'])
        expected_file = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.mp3")
    else:
        cmd.extend(['-f', 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]', '--merge-output-format', 'mp4'])
        expected_file = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.mp4")

    try:
        subprocess.run(cmd, check=True)

        @after_this_request
        def remove_file(response):
            try:
                if os.path.exists(expected_file):
                    os.remove(expected_file)
            except Exception as e:
                print(f"Error: {e}")
            return response

        return send_file(expected_file, as_attachment=True, download_name=f"potongan.{fmt}")

    except Exception as e:
        return f"Gagal memproses video: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
