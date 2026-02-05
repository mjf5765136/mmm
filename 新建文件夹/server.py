from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import base64
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 创建保存照片的目录
UPLOAD_FOLDER = '/tmp/photos' if os.environ.get('VERCEL') else 'photos'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return send_from_directory('.', 'frontend.html')

@app.route('/admin')
def admin():
    return send_from_directory('.', 'backend.html')

@app.route('/upload', methods=['POST'])
def upload_photo():
    try:
        data = request.json
        image_data = data['image'].split(',')[1]  # 移除 data:image/png;base64, 前缀
        
        # 生成随机分数 (60-99)
        score = random.randint(60, 99)
        
        # 保存图片
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'photo_{timestamp}_{score}.png'
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, 'wb') as f:
            f.write(base64.b64decode(image_data))
        
        return jsonify({'success': True, 'score': score, 'filename': filename})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/photos', methods=['GET'])
def get_photos():
    try:
        photos = []
        for filename in os.listdir(UPLOAD_FOLDER):
            if filename.endswith('.png'):
                # 从文件名提取分数
                score = filename.split('_')[-1].replace('.png', '')
                photos.append({
                    'filename': filename,
                    'score': score,
                    'path': f'/photos/{filename}'
                })
        # 按时间倒序排列
        photos.sort(key=lambda x: x['filename'], reverse=True)
        return jsonify({'success': True, 'photos': photos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/photos/<filename>')
def get_photo(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/delete/<filename>', methods=['DELETE'])
def delete_photo(filename):
    try:
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return jsonify({'success': True, 'message': '删除成功'})
        else:
            return jsonify({'success': False, 'error': '文件不存在'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
