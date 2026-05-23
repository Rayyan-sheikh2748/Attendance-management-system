"""Face recognition helpers; optional when dlib/face_recognition is unavailable."""

FACE_RECOGNITION_AVAILABLE = False

try:
    import face_recognition
    import numpy as np

    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    face_recognition = None
    np = None


def encode_face_from_image(image_path):
    if not FACE_RECOGNITION_AVAILABLE:
        return None, 'Face recognition is not installed (dlib build failed). Register students manually or install Visual C++ build tools.'
    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)
    if not encodings:
        return None, 'No face detected in the image.'
    return encodings[0].tolist(), None


def match_face(encoding_list, known_encodings, known_ids, tolerance=0.5):
    if not FACE_RECOGNITION_AVAILABLE or not encoding_list:
        return None
    unknown = np.array(encoding_list)
    distances = face_recognition.face_distance(known_encodings, unknown)
    best_idx = int(np.argmin(distances))
    if distances[best_idx] <= tolerance:
        return known_ids[best_idx]
    return None
