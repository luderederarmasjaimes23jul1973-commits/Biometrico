from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename
import os, uuid, logging

from sdk_wrapper import FaceSDK
from database_manager import DatabaseManager

app = Flask(__name__, template_folder='templates')
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'web_uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Logging setup
LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
log_file = os.path.join(LOG_DIR, 'facial_web.log')
logger = logging.getLogger('facial_web')
if not logger.handlers:
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.setLevel(logging.INFO)

# Simple in-memory metrics
metrics = {
    'total_requests': 0,
    'compare_requests': 0,
    'register_requests': 0,
    'validate_requests': 0,
    'successful_compares': 0,
    'last_score': None,
}

# Initialize SDK and database manager once at startup
sdk = FaceSDK()
if not sdk.initialize():
    logger.error('Failed to initialize FaceSDK')
    raise RuntimeError('Failed to initialize FaceSDK')

db = DatabaseManager()


def _save_uploaded(f):
    name = secure_filename(str(uuid.uuid4()) + '_' + f.filename)
    p = os.path.join(UPLOAD_DIR, name)
    f.save(p)
    return p


@app.before_request
def before_request():
    metrics['total_requests'] += 1


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/compare', methods=['POST'])
def compare():
    metrics['compare_requests'] += 1
    if 'image1' not in request.files or 'image2' not in request.files:
        logger.warning('Compare called without two files')
        return jsonify({'error': 'Missing files'}), 400

    f1 = request.files['image1']
    f2 = request.files['image2']
    if f1.filename == '' or f2.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    p1 = _save_uploaded(f1)
    p2 = _save_uploaded(f2)

    try:
        t1 = sdk.create_face_template_from_file(p1)
        t2 = sdk.create_face_template_from_file(p2)
        if t1 is None or t2 is None:
            logger.error('Template creation failed for compare')
            return jsonify({'error': 'Failed to create templates'}), 500
        score = float(sdk.compare_faces(t1, t2))
        metrics['last_score'] = score
        if score >= 0:
            metrics['successful_compares'] += 1
        logger.info(f'Compare result: {score} for {os.path.basename(p1)} vs {os.path.basename(p2)}')
        return jsonify({'score': score})
    except Exception as e:
        logger.exception('Error during compare')
        return jsonify({'error': str(e)}), 500
    finally:
        for p in (p1, p2):
            try:
                os.remove(p)
            except Exception:
                pass


@app.route('/register', methods=['POST'])
def register():
    metrics['register_requests'] += 1
    name = request.form.get('name')
    f = request.files.get('image')
    if not name or not f:
        return jsonify({'error': 'Missing name or image'}), 400

    p = _save_uploaded(f)
    try:
        tmpl = sdk.create_face_template_from_file(p)
        if tmpl is None:
            logger.error('Template creation failed during register for %s', name)
            return jsonify({'error': 'Failed to create template'}), 500
        ok = db.register_face(name, tmpl)
        if ok:
            logger.info('Registered face: %s', name)
            return jsonify({'registered': True})
        else:
            logger.error('Database register failed for %s', name)
            return jsonify({'error': 'Failed to register'}), 500
    except Exception as e:
        logger.exception('Error during register')
        return jsonify({'error': str(e)}), 500
    finally:
        try:
            os.remove(p)
        except Exception:
            pass


@app.route('/validate', methods=['POST'])
def validate():
    metrics['validate_requests'] += 1
    name = request.form.get('name')
    f = request.files.get('image')
    if not name or not f:
        return jsonify({'error': 'Missing name or image'}), 400

    stored = db.get_template(name)
    if stored is None:
        return jsonify({'error': 'Unknown user'}), 404

    p = _save_uploaded(f)
    try:
        tmpl = sdk.create_face_template_from_file(p)
        if tmpl is None:
            return jsonify({'error': 'Failed to create template'}), 500
        score = float(sdk.compare_faces(tmpl, stored))
        logger.info('Validate %s -> score %s', name, score)
        return jsonify({'score': score})
    except Exception as e:
        logger.exception('Error during validate')
        return jsonify({'error': str(e)}), 500
    finally:
        try:
            os.remove(p)
        except Exception:
            pass


@app.route('/metrics')
def metrics_endpoint():
    # Return simple JSON metrics
    return jsonify(metrics)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8080'))
    logger.info('Starting web_ui on port %s', port)
    app.run(host='0.0.0.0', port=port, debug=False)
