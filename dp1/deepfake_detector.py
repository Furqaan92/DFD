import os
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np
import tensorflow as tf

from mesonet_loader import load_mesonet


@dataclass(frozen=True)
class DetectorConfig:
    width: int = 256
    height: int = 256
    max_video_samples: int = 20
    frame_interval: int = 15
    face_margin_px: int = 20


class DeepfakeDetector:
    def __init__(self, config: DetectorConfig = DetectorConfig()):
        self.config = config
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        self.model = load_mesonet("MesoInception_DF.h5")
        if self.model is None and os.path.exists("deepfake_model.h5"):
            self.model = tf.keras.models.load_model("deepfake_model.h5")

    def ready(self) -> bool:
        return self.model is not None

    def _detect_face(self, frame) -> Optional[tuple[int, int, int, int]]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        if len(faces) == 0:
            return None

        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        m = self.config.face_margin_px

        x0, y0 = max(0, x - m), max(0, y - m)
        x1 = min(frame.shape[1], x + w + m)
        y1 = min(frame.shape[0], y + h + m)
        if x1 <= x0 or y1 <= y0:
            return None
        return (x0, y0, x1 - x0, y1 - y0)

    def _extract_face(self, frame, bbox) -> Optional[np.ndarray]:
        if not bbox:
            return None
        x, y, w, h = bbox
        face = frame[y : y + h, x : x + w]
        if face.size == 0:
            return None
        return cv2.resize(face, (self.config.width, self.config.height))

    def _preprocess(self, face: np.ndarray) -> np.ndarray:
        face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
        face = face.astype(np.float32) / 255.0
        return np.expand_dims(face, 0)

    def analyze_frame(self, frame) -> Optional[float]:
        """
        Returns authenticity in [0,1], where 1=real/authentic and 0=fake.
        """
        try:
            if self.model is None:
                return None
            if frame is None or frame.size == 0:
                return None

            bbox = self._detect_face(frame)
            if not bbox:
                return None

            face = self._extract_face(frame, bbox)
            if face is None:
                return None

            face_img = self._preprocess(face)
            pred = self.model.predict(face_img, verbose=0)

            if isinstance(pred, (list, tuple)):
                pred = pred[0]
            pred = np.array(pred).reshape(-1)

            if pred.size == 1:
                fake_prob = float(pred[0])
            else:
                fake_prob = float(pred[min(1, pred.size - 1)])

            fake_prob = float(np.clip(fake_prob, 0.0, 1.0))
            return float(1.0 - fake_prob)
        except Exception:
            return None

    def analyze_video(
        self,
        path: str,
        interval: Optional[int] = None,
        *,
        include_frame_scores: bool = False,
    ):
        try:
            vid = cv2.VideoCapture(path)
            if not vid.isOpened():
                return None

            scores = []
            frame_scores = []
            frame_count, samples = 0, 0
            interval = interval if interval is not None else self.config.frame_interval

            while samples < self.config.max_video_samples:
                success, frame = vid.read()
                if not success:
                    break

                if frame_count % interval == 0:
                    score = self.analyze_frame(frame)
                    if score is not None:
                        scores.append(score)
                        if include_frame_scores:
                            frame_scores.append(
                                {
                                    "sample_idx": samples,
                                    "frame_idx": frame_count,
                                    "authenticity": float(score),
                                }
                            )
                        samples += 1

                frame_count += 1

            vid.release()
            if not scores:
                return None

            result = {
                "mean": float(np.mean(scores)),
                "std": float(np.std(scores)),
                "frames": frame_count,
                "samples": samples,
            }
            if include_frame_scores:
                result["frame_scores"] = frame_scores
            return result
        except Exception:
            return None

    def analyze_image(self, path: str):
        try:
            img = cv2.imread(path)
            if img is None:
                return None
            auth = self.analyze_frame(img)
            if auth is None:
                return None
            score = int(auth * 100)
            return {
                "authenticity_score": score,
                "confidence": int(max(auth, 1 - auth) * 100),
                "label": "AUTHENTIC" if score > 50 else "LIKELY DEEPFAKE",
                "raw_score": float(auth),
            }
        except Exception:
            return None

