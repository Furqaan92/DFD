# DFD
You can paste this directly into your root `README.md`:

```markdown
# DFD — DeepFake Detector (Flask + MesoNet)

A lightweight web app that analyzes uploaded **videos** and **images** for likely deepfake manipulation using a MesoNet-style model pipeline.

## Features

- Upload and analyze both **video** and **image** files from a browser UI
- Returns:
  - authenticity score (0-100)
  - confidence
  - prediction label (`AUTHENTIC` or `LIKELY DEEPFAKE`)
- For videos, performs sampled frame analysis and aggregates scores
- Simple Flask backend with clean project structure for extension

## Project Structure

```text
dp1/
  app.py                  # Flask app + /predict endpoint
  deepfake_detector.py    # Video/image analysis pipeline
  mesonet_arch.py         # MesoNet model architecture
  mesonet_loader.py       # Model loading helper
  models/                 # Trained model weights
  templates/
    index.html            # UI template
  static/
    css/style.css         # Styling
    js/script.js          # Frontend upload + response handling
```

## How It Works

1. User uploads a file from the web page.
2. Frontend sends it to Flask `POST /predict`.
3. Backend validates extension and routes to:
   - `analyze_video(...)` for video
   - `analyze_image(...)` for image
4. Detector runs preprocessing + model inference.
5. API returns JSON with score, confidence, and label.

## Requirements

- Python 3.8+ (recommended)
- Conda (recommended on Windows)
- Key Python packages:
  - TensorFlow
  - Flask
  - OpenCV (`opencv-python`)
  - NumPy

## Setup (Conda recommended)

```bash
# create env (example)
conda create -n tensorflow_gpuenv python=3.9 -y
conda activate tensorflow_gpuenv

# install deps
pip install tensorflow flask opencv-python numpy
```

## Run Locally

From the `dp1` folder:

```bash
python app.py
```

Then open:

- `http://127.0.0.1:5000`

## API

### `POST /predict`

Accepts multipart form data with file field: `file`

#### Response (success)

```json
{
  "authenticity_score": 73,
  "confidence": 73,
  "label": "AUTHENTIC"
}
```

For videos, may also include summary metadata such as sampled frames.

#### Response (error)

```json
{
  "error": "Analysis failed"
}
```

## Version Notes

Behavior may vary by TensorFlow/CUDA/cuDNN combinations on Windows.

If you need to record exact versions, run:

```bash
python -c "import sys; print('python', sys.version.split()[0])"
python -c "import tensorflow as tf; print('tensorflow', tf.__version__)"
python -c "import flask; print('flask', flask.__version__)"
python -c "import cv2; print('opencv-python', cv2.__version__)"
python -c "import numpy as np; print('numpy', np.__version__)"
```

## Open-Source Credits

This project builds on open-source tools and ideas:

- **Flask** / **Werkzeug** for web serving
- **TensorFlow** for model execution
- **OpenCV** for image/video processing
- **NumPy** for numeric operations
- **MesoNet-style deepfake detection approach** inspired by published research and community implementations

## Disclaimer

This tool provides a probabilistic signal, not a definitive forensic verdict.  
Use outputs as an aid, and combine with additional verification steps for high-stakes decisions.
```

Also, I checked your repo listing and `dp1` currently does **not** show a `README.md`, which is why copying from there wasn’t possible in GitHub right now ([repo](https://github.com/Furqaan92/DFD), [dp1 folder](https://github.com/Furqaan92/DFD/tree/main/dp1)).
