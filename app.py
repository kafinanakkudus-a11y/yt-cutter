import os, uuid, subprocess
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
    quality = request.form.get('quality')

    if not url or not start_time or not end_time:
        return "Data tidak lengkap!", 400

    file_id = str(uuid.uuid4())
    time_range = f"*{start_time}-{end_time}"
    out_tpl = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.%(ext)s")
    cmd = ['yt-dlp', '--download-sections', time_range, '--force-keyframes-at-cuts', '-o', out_tpl, url]

    if fmt == 'mp3':
        br = quality if quality in ['320','256','192','128','64'] else '192'
        cmd.extend(['-x', '--audio-format', 'mp3', '--audio-quality', f"{br}K"])
        expected_file = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.mp3")
        dl_name = f"potongan_{br}kbps.mp3"
    else:
        res = quality if quality in ['1080','720','480','360','240','144'] else '720'
        sel = f"bestvideo[height<={res}][ext=mp4]+bestaudio[ext=m4a]/best[height<={res}][ext=mp4]/best[height<={res}]"
        cmd.extend(['-f', sel, '--merge-output-format', 'mp4'])
        expected_file = os.path.join(DOWNLOAD_FOLDER, f"{file_id}.mp4")
        dl_name = f"potongan_{res}p.mp4"

    try:
        subprocess.run(cmd, check=True)
        @after_this_request
        def remove_file(response):
            if os.path.exists(expected_file):
                os.remove(expected_file)
            return response
        return send_file(expected_file, as_attachment=True, download_name=dl_name)
    except Exception as e:
        return f"Gagal memproses: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
