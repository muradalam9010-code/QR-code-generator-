from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import qrcode
import os
from PIL import Image
import uuid

app = Flask(__name__)
CORS(app)

# Create directories
QR_UPLOADS = 'static/qr_codes'
os.makedirs(QR_UPLOADS, exist_ok=True)

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_qr():
    """Generate QR code"""
    try:
        data = request.json.get('data', '').strip()
        color = request.json.get('color', '#000000')
        bg_color = request.json.get('bg_color', '#FFFFFF')
        size = request.json.get('size', 10)
        
        if not data:
            return jsonify({'success': False, 'error': 'Please enter data'}), 400
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=size,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color=color, back_color=bg_color)
        
        # Save to file
        unique_id = str(uuid.uuid4())
        filename = f"{unique_id}.png"
        filepath = os.path.join(QR_UPLOADS, filename)
        img.save(filepath)
        
        return jsonify({
            'success': True,
            'id': unique_id,
            'image_url': f'/static/qr_codes/{filename}',
            'message': 'QR code generated successfully'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/download/<qr_id>')
def download_qr(qr_id):
    """Download QR code"""
    try:
        filepath = os.path.join(QR_UPLOADS, f'{qr_id}.png')
        if not os.path.exists(filepath):
            return jsonify({'success': False, 'error': 'QR code not found'}), 404
        
        return send_file(filepath, mimetype='image/png', as_attachment=True, 
                        download_name=f'qrcode_{qr_id}.png')
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8000, use_reloader=False)
