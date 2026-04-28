from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import tensorflow as tf
from deepfake_detector import DeepfakeDetector

ALLOWED_IMG = {'png', 'jpg', 'jpeg'}
ALLOWED_VID = {'mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

detector = DeepfakeDetector()
if detector.ready():
    print("✅ Detector ready")
else:
    print("❌ No model found. Put weights in models/mesonet/ or deepfake_model.h5 in project root.")

@app.route('/')
def index():
    return render_template('index.html')

@app.after_request
def disable_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'No file selected'}), 400
    
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    is_video = ext in ALLOWED_VID
    is_image = ext in ALLOWED_IMG
    
    if not (is_video or is_image):
        return jsonify({'error': 'Invalid file type'}), 400
    
    filename = secure_filename(file.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(path)
    
    try:
        if not detector.ready():
            return jsonify({'error': 'Model not loaded'}), 500

        result = (
            detector.analyze_video(path, include_frame_scores=True)
            if is_video
            else detector.analyze_image(path)
        )
        if not result:
            return jsonify({'error': 'Analysis failed'}), 500
        
        if is_video:
            if "frame_scores" in result:
                print("=== Frame analysis (sampled) ===")
                for fs in result["frame_scores"]:
                    print(
                        f"sample={fs['sample_idx']:02d} frame={fs['frame_idx']:05d} authenticity={fs['authenticity']:.4f}"
                    )
            mean_auth = result['mean']
            auth = int(mean_auth * 100)
            return jsonify({
                'authenticity_score': auth,
                'confidence': int(max(mean_auth, 1-mean_auth)*100),
                'label': 'AUTHENTIC' if auth > 50 else 'LIKELY DEEPFAKE',
                'frames': result['frames'],
                'samples': result['samples']
            })
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(path):
            os.remove(path)

if __name__ == '__main__':
    print("Starting on http://localhost:5000")
    app.run(debug=False, port=5000, use_reloader=False)