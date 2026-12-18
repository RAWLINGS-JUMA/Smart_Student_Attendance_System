"""OpenCV-backed face detection and recognition helpers.

Recognition uses LBPH via ``opencv-contrib-python``. The module degrades
gracefully when OpenCV/contrib is unavailable so the rest of the system keeps
working and the UI can show a clear installation message.
"""

import pickle

from django.core.files.base import ContentFile

try:
    import cv2
    import numpy as np

    _CASCADE_PATH = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    _FACE_CASCADE = cv2.CascadeClassifier(_CASCADE_PATH)
    _HAS_CONTRIB = hasattr(cv2, 'face') and hasattr(cv2.face, 'LBPHFaceRecognizer_create')
except ImportError:  # pragma: no cover - depends on environment
    cv2 = None
    np = None
    _FACE_CASCADE = None
    _HAS_CONTRIB = False

FACE_SIZE = (200, 200)
DEFAULT_CONFIDENCE_MAX = 75.0


class FaceServiceError(Exception):
    """User-facing error raised for unusable images or missing dependency."""


def is_available():
    return (
        cv2 is not None
        and np is not None
        and _FACE_CASCADE is not None
        and not _FACE_CASCADE.empty()
        and _HAS_CONTRIB
    )


def _require_available():
    if not is_available():
        raise FaceServiceError(
            'Facial recognition is not installed. Run: pip install opencv-contrib-python'
        )


def detect_faces(image_bytes):
    """Return a list of cropped, grayscale, normalised face arrays."""
    _require_available()
    data = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise FaceServiceError('The uploaded file is not a valid image.')
    grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    grey = cv2.equalizeHist(grey)
    faces = _FACE_CASCADE.detectMultiScale(
        grey, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    )
    if len(faces) == 0:
        raise FaceServiceError('No face was detected. Upload a clear, front-facing photo.')
    if len(faces) > 1:
        raise FaceServiceError(
            'More than one face was detected. Upload a photo containing one student only.'
        )
    x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
    crop = grey[y:y + h, x:x + w]
    return [cv2.resize(crop, FACE_SIZE, interpolation=cv2.INTER_AREA)]


def build_encoding(image_bytes, label=1):
    """Create the stored face encoding for one registered student."""
    faces = detect_faces(image_bytes)
    return pickle.dumps({
        'labels': np.array([label], dtype=np.int32),
        'faces': faces,
    })


def _load_encoding(encoding):
    try:
        data = pickle.loads(bytes(encoding))
        labels = np.asarray(data['labels'], dtype=np.int32)
        faces = [np.asarray(face, dtype=np.uint8) for face in data['faces']]
        if not faces or len(labels) != len(faces):
            raise ValueError('invalid encoding')
        return labels, faces
    except Exception as exc:  # noqa: BLE001 - malformed DB data should be handled
        raise FaceServiceError('The stored face template is invalid. Please re-register.') from exc


def match_students(image_bytes, templates, confidence_max=DEFAULT_CONFIDENCE_MAX):
    """Match an uploaded image against registered student templates.

    ``templates`` is an iterable of FacialTemplate objects. Returns a list of
    dicts ordered by confidence (lower LBPH distance = better match).
    """
    _require_available()
    probe_faces = detect_faces(image_bytes)
    probe = probe_faces[0]

    labels = []
    samples = []
    label_to_student = {}
    next_label = 1
    for template in templates:
        if not template.is_usable:
            continue
        template_labels, encoded_faces = _load_encoding(template.encoding)
        for idx, sample in enumerate(encoded_faces):
            label_to_student[next_label] = template.student
            labels.append(next_label)
            samples.append(sample)
            next_label += 1

    if not samples:
        return []

    try:
        recogniser = cv2.face.LBPHFaceRecognizer_create()
        recogniser.train(
            np.array(samples, dtype=np.uint8),
            np.array(labels, dtype=np.int32),
        )
        predicted_label, distance = recogniser.predict(probe)
    except cv2.error as exc:
        raise FaceServiceError(
            'The face recognition engine could not process the image. '
            'Ensure opencv-contrib-python and numpy versions match requirements.txt.'
        ) from exc
    student = label_to_student.get(int(predicted_label))
    if student is None or float(distance) > confidence_max:
        return []
    return [{
        'student_id': student.id,
        'student': student,
        'confidence': round(float(distance), 2),
    }]


def uploaded_image_bytes(uploaded_file):
    uploaded_file.seek(0)
    data = uploaded_file.read()
    uploaded_file.seek(0)
    return data


def _image_extension(uploaded_file):
    name = uploaded_file.name or ''
    if '.' in name:
        candidate = '.' + name.rsplit('.', 1)[1].lower()
        if candidate in {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}:
            return candidate
    return '.jpg'


def _file_copy(uploaded_file):
    uploaded_file.seek(0)
    content = ContentFile(uploaded_file.read())
    uploaded_file.seek(0)
    return content


def save_template_image(template, uploaded_file):
    filename = f"{template.student.registration_number}_face{_image_extension(uploaded_file)}"
    if template.image:
        template.image.delete(save=False)
    template.image.save(filename, _file_copy(uploaded_file), save=False)


def save_student_photo(student, uploaded_file):
    """Save uploaded image as the student's profile photo as well."""
    filename = f"{student.registration_number}_profile{_image_extension(uploaded_file)}"
    if student.photo:
        student.photo.delete(save=False)
    student.photo.save(filename, _file_copy(uploaded_file), save=False)
