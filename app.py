from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from gtts import gTTS
from langdetect import detect, detect_langs, DetectorFactory
from bytez import Bytez
import os
import tempfile
import uuid
from datetime import datetime

# Set seed for consistent language detection results
DetectorFactory.seed = 0

app = Flask(__name__)
CORS(app)

# Create temp directory for audio files
TEMP_DIR = tempfile.gettempdir()
AUDIO_DIR = os.path.join(TEMP_DIR, 'gtts_audio')
os.makedirs(AUDIO_DIR, exist_ok=True)

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Google Text-to-Speech API & Video Generation',
        'version': '1.0.0',
        'endpoints': {
            '/': 'API information',
            '/tts': 'Convert text to speech (POST)',
            '/video': 'Generate video from text (POST)',
            '/detect': 'Detect language from text (POST)',
            '/languages': 'Get supported languages (GET)',
            '/health': 'Health check (GET)'
        }
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/languages', methods=['GET'])
def get_languages():
    from gtts.lang import tts_langs
    languages = tts_langs()
    return jsonify({
        'languages': languages,
        'count': len(languages)
    })

@app.route('/detect', methods=['POST'])
def detect_language():
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({'error': 'Missing required field: text'}), 400

        text = data['text']
        detailed = data.get('detailed', False)

        if not text.strip():
            return jsonify({'error': 'Text cannot be empty'}), 400

        if detailed:
            # Get detailed probabilities for all possible languages
            lang_probs = detect_langs(text)
            results = [{'lang': str(lang).split(':')[0], 'probability': float(str(lang).split(':')[1])}
                      for lang in lang_probs]
            return jsonify({
                'detected_languages': results,
                'primary_language': results[0]['lang'] if results else None
            })
        else:
            # Get single most likely language
            detected_lang = detect(text)
            return jsonify({
                'detected_language': detected_lang
            })

    except Exception as e:
        return jsonify({'error': f'Language detection failed: {str(e)}'}), 500

@app.route('/tts', methods=['POST'])
def text_to_speech():
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({'error': 'Missing required field: text'}), 400

        text = data['text']
        lang = data.get('lang', None)
        slow = data.get('slow', False)
        auto_detect = data.get('auto_detect', False)

        if not text.strip():
            return jsonify({'error': 'Text cannot be empty'}), 400

        # Auto-detect language if requested or no language specified
        if auto_detect or lang is None:
            try:
                detected_lang = detect(text)
                lang = detected_lang
            except Exception as e:
                # Fall back to English if detection fails
                lang = 'en'

        # Generate unique filename
        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(AUDIO_DIR, filename)

        # Generate speech
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(filepath)

        # Send file and clean up
        response = send_file(
            filepath,
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name=f'speech_{filename}'
        )

        # Schedule file deletion after sending
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except:
                pass

        return response

    except ValueError as e:
        return jsonify({'error': f'Invalid language code: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/video', methods=['POST'])
def generate_video():
    try:
        data = request.get_json()

        if not data or 'prompt' not in data:
            return jsonify({'error': 'Missing required field: prompt'}), 400

        prompt = data['prompt']

        if not prompt.strip():
            return jsonify({'error': 'Prompt cannot be empty'}), 400

        # Get Bytez API key from environment
        bytez_api_key = os.environ.get('BYTEZ_API_KEY')
        if not bytez_api_key:
            return jsonify({'error': 'BYTEZ_API_KEY environment variable not set'}), 500

        # Initialize Bytez SDK
        sdk = Bytez(bytez_api_key)

        # Choose the video generation model
        model = sdk.model("ali-vilab/text-to-video-ms-1.7b")

        # Generate video
        error, output = model.run(prompt)

        if error:
            return jsonify({'error': error}), 500

        return jsonify({'output': output})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'production') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug)
