# Google Text-to-Speech API

Simple REST API for converting text to speech using Google Text-to-Speech (gTTS) with automatic language detection.

## Features

- Text-to-speech conversion with 100+ languages
- Automatic language detection
- Detailed language probability analysis
- Adjustable speech speed
- RESTful API design

## Installation

```bash
pip install -r requirements.txt
```

## Local Usage

Start the server:
```bash
python app.py
```

The API will run on `http://localhost:5000`

## Deploy to Render

### Option 1: Using Render Dashboard

1. Push your code to a GitHub repository
2. Go to [Render Dashboard](https://dashboard.render.com/)
3. Click "New +" and select "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name**: gtts-api (or your preferred name)
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
6. Click "Create Web Service"

### Option 2: Using render.yaml (Infrastructure as Code)

1. Push your code to a GitHub repository (render.yaml included)
2. Go to [Render Dashboard](https://dashboard.render.com/)
3. Click "New +" and select "Blueprint"
4. Connect your GitHub repository
5. Render will automatically detect `render.yaml` and deploy

### Option 3: Manual Deploy

```bash
# Initialize git repository
git init
git add .
git commit -m "Initial commit"

# Push to GitHub
git remote add origin YOUR_GITHUB_REPO_URL
git push -u origin main

# Then follow Option 1 or 2
```

### Environment Variables (Optional)

In Render dashboard, you can set:
- `FLASK_ENV`: Set to `development` for debug mode (default: production)

## Endpoints

### GET `/`
API information and available endpoints

### GET `/health`
Health check endpoint

### GET `/languages`
Get list of supported language codes

**Response:**
```json
{
  "languages": {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    ...
  },
  "count": 100
}
```

### POST `/detect`
Detect the language of provided text

**Request Body:**
```json
{
  "text": "Hello, world!",
  "detailed": false
}
```

**Parameters:**
- `text` (required): Text to analyze
- `detailed` (optional): Return probability scores for all detected languages (default: false)

**Response (simple):**
```json
{
  "detected_language": "en"
}
```

**Response (detailed):**
```json
{
  "detected_languages": [
    {"lang": "en", "probability": 0.9999},
    {"lang": "fr", "probability": 0.0001}
  ],
  "primary_language": "en"
}
```

### POST `/tts`
Convert text to speech and download MP3 file

**Request Body:**
```json
{
  "text": "Hello, world!",
  "lang": "en",
  "slow": false,
  "auto_detect": false
}
```

**Parameters:**
- `text` (required): Text to convert to speech
- `lang` (optional): Language code (auto-detected if not provided)
- `slow` (optional): Slower speech speed (default: false)
- `auto_detect` (optional): Force automatic language detection (default: false)

**Response:**
MP3 audio file download

## Example Usage

### Language Detection

**cURL (Simple):**
```bash
curl -X POST http://localhost:5000/detect \
  -H "Content-Type: application/json" \
  -d '{"text":"Bonjour le monde"}'
```

**cURL (Detailed):**
```bash
curl -X POST http://localhost:5000/detect \
  -H "Content-Type: application/json" \
  -d '{"text":"Bonjour le monde","detailed":true}'
```

**Python:**
```python
import requests

# Simple detection
response = requests.post('http://localhost:5000/detect', json={
    'text': 'Hola mundo'
})
print(response.json())  # {'detected_language': 'es'}

# Detailed detection
response = requests.post('http://localhost:5000/detect', json={
    'text': 'Hola mundo',
    'detailed': True
})
print(response.json())
```

### Text-to-Speech

**cURL (With specified language):**
```bash
curl -X POST http://localhost:5000/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello world","lang":"en"}' \
  -o output.mp3
```

**cURL (Auto-detect language):**
```bash
curl -X POST http://localhost:5000/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Bonjour le monde","auto_detect":true}' \
  -o output.mp3
```

**Python:**
```python
import requests

# With specified language
response = requests.post('http://localhost:5000/tts', json={
    'text': 'Hello, world!',
    'lang': 'en',
    'slow': False
})

with open('output.mp3', 'wb') as f:
    f.write(response.content)

# Auto-detect language
response = requests.post('http://localhost:5000/tts', json={
    'text': 'こんにちは世界',
    'auto_detect': True
})

with open('japanese.mp3', 'wb') as f:
    f.write(response.content)
```

**JavaScript:**
```javascript
// With specified language
fetch('http://localhost:5000/tts', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    text: 'Hello, world!',
    lang: 'en',
    slow: false
  })
})
.then(res => res.blob())
.then(blob => {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'speech.mp3';
  a.click();
});

// Auto-detect language
fetch('http://localhost:5000/tts', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    text: 'Hola mundo',
    auto_detect: true
  })
})
.then(res => res.blob())
.then(blob => {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'speech.mp3';
  a.click();
});
```

## Common Language Codes

- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `zh-CN` - Chinese (Simplified)
- `ja` - Japanese
- `ko` - Korean
- `ar` - Arabic

## Error Responses

```json
{
  "error": "Error message description"
}
```

## License

MIT
