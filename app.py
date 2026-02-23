import yt_dlp
import os
import logging
import traceback
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import uuid
import threading
import time

app = Flask(__name__)
CORS(app)  # للسماح بطلبات من الفرونت إند


@app.route('/')
def index():
    """
    تقديم الصفحة الرئيسية
    """
    return send_from_directory('.', 'index.html')


# setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

# مجلد لحفظ الملفات المحملة
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

# Dictionary لتتبع حالة التحميلات
downloads_progress = {}


def progress_hook(d, download_id):
    """
    دالة لتتبع تقدم التحميل
    """
    if d['status'] == 'downloading':
        # حساب النسبة المئوية
        total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
        downloaded = d.get('downloaded_bytes', 0)
        
        if total > 0:
            percentage = int((downloaded / total) * 100)
        else:
            percentage = 0
        
        # حساب السرعة والوقت المتبقي
        speed = d.get('speed', 0)
        eta = d.get('eta', 0)
        
        # تحديث حالة التحميل
        downloads_progress[download_id] = {
            'status': 'downloading',
            'percentage': percentage,
            'downloaded': downloaded,
            'total': total,
            'speed': speed,
            'eta': eta,
            'filename': d.get('filename', '')
        }
        
    elif d['status'] == 'finished':
        downloads_progress[download_id] = {
            'status': 'finished',
            'percentage': 100,
            'filename': d.get('filename', '')
        }
    elif d['status'] == 'error':
        downloads_progress[download_id] = {
            'status': 'error',
            'percentage': 0,
            'error': 'حدث خطأ أثناء التحميل'
        }


def download_video_thread(url, download_id):
    """
    دالة للتحميل في thread منفصل
    """
    try:
        # Use a more compatible format selection and clearer options.
        # Some videos don't provide separate bestvideo+bestaudio streams; falling back to a combined best helps avoid "Requested format is not available" errors.
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'noplaylist': True,
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(DOWNLOAD_FOLDER, f'{download_id}_%(title)s.%(ext)s'),
            'progress_hooks': [lambda d: progress_hook(d, download_id)],
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            },
            'no_warnings': True,
            'ignoreerrors': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # البحث عن الملف النهائي وتحديث الحالة
        final_file = None
        for fname in os.listdir(DOWNLOAD_FOLDER):
            if fname.startswith(download_id) and not fname.endswith('.part'):
                final_file = os.path.join(DOWNLOAD_FOLDER, fname)
                break

        downloads_progress[download_id].update({
            'status': 'completed',
            'percentage': 100,
            'filename': final_file or ''
        })

    except Exception as e:
        logging.error('Download error for id %s: %s', download_id, str(e))
        logging.error(traceback.format_exc())
        downloads_progress[download_id] = {
            'status': 'error',
            'percentage': 0,
            'error': str(e)
        }


@app.route('/api/download', methods=['POST'])
def start_download():
    """
    بدء عملية التحميل
    """
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'الرجاء إدخال رابط صحيح'}), 400
    
    # توليد ID فريد للتحميل
    download_id = str(uuid.uuid4())
    
    # تهيئة حالة التحميل
    downloads_progress[download_id] = {
        'status': 'starting',
        'percentage': 0
    }
    
    # بدء التحميل في thread منفصل
    thread = threading.Thread(target=download_video_thread, args=(url, download_id))
    thread.start()
    
    return jsonify({
        'success': True,
        'download_id': download_id,
        'message': 'بدأ التحميل بنجاح'
    })


@app.route('/api/progress/<download_id>', methods=['GET'])
def get_progress(download_id):
    """
    الحصول على حالة التحميل
    """
    if download_id not in downloads_progress:
        return jsonify({'error': 'التحميل غير موجود'}), 404
    
    progress = downloads_progress[download_id]
    
    return jsonify({
        'status': progress.get('status'),
        'percentage': progress.get('percentage', 0),
        'downloaded': progress.get('downloaded', 0),
        'total': progress.get('total', 0),
        'speed': progress.get('speed', 0),
        'eta': progress.get('eta', 0),
        'filename': progress.get('filename', ''),
        'error': progress.get('error', None)
    })


@app.route('/api/download-file/<download_id>', methods=['GET'])
def download_file(download_id):
    """
    تحميل الملف المكتمل
    """
    if download_id not in downloads_progress:
        return jsonify({'error': 'التحميل غير موجود'}), 404

    progress = downloads_progress[download_id]

    if progress.get('status') != 'completed':
        return jsonify({'error': 'التحميل لم يكتمل بعد'}), 400

    # البحث عن الملف النهائي بناءً على download_id (يتجاهل ملفات .part المؤقتة)
    for fname in os.listdir(DOWNLOAD_FOLDER):
        if fname.startswith(download_id) and not fname.endswith('.part'):
            file_path = os.path.join(DOWNLOAD_FOLDER, fname)
            if os.path.isfile(file_path):
                return send_file(file_path, as_attachment=True)

    return jsonify({'error': 'الملف غير موجود'}), 404


@app.route('/api/cleanup', methods=['POST'])
def cleanup_downloads():
    """
    حذف الملفات القديمة
    """
    try:
        for filename in os.listdir(DOWNLOAD_FOLDER):
            file_path = os.path.join(DOWNLOAD_FOLDER, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        
        downloads_progress.clear()
        
        return jsonify({'success': True, 'message': 'تم حذف الملفات بنجاح'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """
    للتأكد من أن السيرفر يعمل
    """
    return jsonify({'status': 'running', 'message': 'السيرفر يعمل بنجاح'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
