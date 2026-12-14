from flask import Flask, request, jsonify, send_file, render_template
import yt_dlp
import os
import tempfile
import shutil
import json

app = Flask(__name__)

DOWNLOAD_DIR = tempfile.mkdtemp(prefix='ytdl_')

@app.route('/')
def index():
    return render_template('index.html')

@app.before_request
def ensure_json():
    if request.method in ['POST', 'PUT', 'PATCH'] and request.path in ['/download', '/info']:
        content_type = request.headers.get('Content-Type', '')
        if 'application/json' not in content_type:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        try:
            request.get_json(force=True)
        except Exception:
            return jsonify({'error': 'Invalid JSON body'}), 400

@app.errorhandler(400)
def handle_400(e):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(500)
def handle_500(e):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(Exception)
def handle_error(e):
    return jsonify({'error': str(e)}), 500

@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web', 'tv_embedded', 'ios'],
                    'player_skip': ['configs', 'webpage'],
                    'skip': ['hls', 'dash'],
                }
            },
            'http_headers': {
                'User-Agent': 'com.google.android.youtube/19.09.37 (Linux; U; Android 13) gzip',
            },
            'retries': 3,
            'fragment_retries': 3,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
        if os.path.exists(filename):
            return send_file(filename, as_attachment=True, download_name=os.path.basename(filename))
        else:
            return jsonify({'error': 'Download failed'}), 500
            
    except yt_dlp.utils.DownloadError as e:
        return jsonify({'error': f'Download failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/info', methods=['POST'])
def get_info():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web', 'tv_embedded', 'ios'],
                    'player_skip': ['configs', 'webpage'],
                    'skip': ['hls', 'dash'],
                }
            },
            'http_headers': {
                'User-Agent': 'com.google.android.youtube/19.09.37 (Linux; U; Android 13) gzip',
            },
            'retries': 3,
            'fragment_retries': 3,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
        formats = []
        for f in info.get('formats', []):
            if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                formats.append({
                    'format_id': f.get('format_id'),
                    'ext': f.get('ext'),
                    'resolution': f.get('resolution'),
                    'filesize': f.get('filesize'),
                    'format_note': f.get('format_note'),
                })
        
        if not formats:
            return jsonify({
                'error': 'No downloadable formats found. This video may be age-restricted, region-locked, a YouTube Short, or removed.',
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
            }), 400
        
        return jsonify({
            'title': info.get('title'),
            'thumbnail': info.get('thumbnail'),
            'duration': info.get('duration'),
            'formats': formats[:10],
        })
        
    except yt_dlp.utils.DownloadError as e:
        return jsonify({'error': f'Failed to get info: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)