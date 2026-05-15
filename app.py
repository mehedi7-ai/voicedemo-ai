import os
import uuid
import threading
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv
from scraper import scrape_business
from voice import generate_voice, pick_voice
from pitch import analyze_business

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

jobs = {}
JOB_TIMEOUT = 120  # seconds — extended for Claude API latency


def generate_script(business_info):
    name        = business_info.get('name', '')
    description = business_info.get('description', '')
    content     = business_info.get('content', '')[:300]

    script = f"Hello! Welcome to {name}. "
    if description:
        script += description + " "
    else:
        script += "We are dedicated to providing exceptional service. "
    script += (
        "Our team is committed to delivering the best experience for every customer. "
        "Whether you need information, support, or our services, we are here to help. "
    )
    if content:
        script += content[:150] + " "
    script += f"Thank you for choosing {name}. We look forward to serving you!"
    return script


def _set_timeout(job_id):
    time.sleep(JOB_TIMEOUT)
    job = jobs.get(job_id, {})
    if job.get('status') not in ('done', 'error'):
        jobs[job_id]['status'] = 'error'
        jobs[job_id]['error'] = (
            f"Generation timed out after {JOB_TIMEOUT} seconds. Please try again."
        )


# ── VOICE DEMO ─────────────────────────────────────────────────────────────

def run_generation(job_id, input_val, gender='male'):
    try:
        jobs[job_id]['status'] = 'scraping'
        business_info = scrape_business(input_val)
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id]['status'] = 'scripting'
        script = generate_script(business_info)
        scraped_note = '' if business_info.get('scraped', True) else (
            ' (website unreachable — script generated from business name)'
        )
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id]['status'] = 'voicing'
        voice_id = pick_voice(business_info['name'], gender=gender)
        audio_filename = f"demo_{job_id}.wav"
        generate_voice(script, voice_id, output_file=os.path.join("output", audio_filename))
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id].update({
            'status': 'done',
            'name': business_info['name'],
            'url': business_info['url'],
            'script': script,
            'audio_file': audio_filename,
            'note': scraped_note,
        })

    except RuntimeError as e:
        if jobs[job_id].get('status') != 'error':
            jobs[job_id].update({'status': 'error', 'error': str(e)})
    except Exception as e:
        if jobs[job_id].get('status') != 'error':
            jobs[job_id].update({'status': 'error', 'error': f"Unexpected error: {e}"})


@app.route('/generate', methods=['POST'])
def generate():
    body      = request.json or {}
    input_val = body.get('input', '').strip()
    gender    = body.get('gender', 'male')
    if gender not in ('male', 'female'):
        gender = 'male'
    if not input_val:
        return jsonify({'error': 'Please enter a URL or business name'}), 400

    job_id = str(uuid.uuid4())
    jobs[job_id] = {'status': 'starting'}

    threading.Thread(target=run_generation, args=(job_id, input_val, gender), daemon=True).start()
    threading.Thread(target=_set_timeout,   args=(job_id,),                   daemon=True).start()
    return jsonify({'job_id': job_id})


# ── PITCH MODE ──────────────────────────────────────────────────────────────

def run_pitch(job_id, input_val):
    try:
        jobs[job_id]['status'] = 'scraping'
        business_info = scrape_business(input_val)
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id]['status'] = 'analyzing'
        analysis = analyze_business(business_info)
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id]['status'] = 'voicing'
        voice_id = pick_voice(business_info['name'], gender='male')
        audio_filename = f"pitch_{job_id}.wav"
        generate_voice(
            analysis['pitch_script'],
            voice_id,
            output_file=os.path.join("output", audio_filename),
        )
        if jobs[job_id].get('status') == 'error':
            return

        jobs[job_id].update({
            'status': 'done',
            'name': business_info['name'],
            'url': business_info['url'],
            'industry': analysis['industry'],
            'pain_points': analysis['pain_points'],
            'ai_opportunities': analysis['ai_opportunities'],
            'pitch_script': analysis['pitch_script'],
            'audio_file': audio_filename,
        })

    except RuntimeError as e:
        if jobs[job_id].get('status') != 'error':
            jobs[job_id].update({'status': 'error', 'error': str(e)})
    except Exception as e:
        if jobs[job_id].get('status') != 'error':
            jobs[job_id].update({'status': 'error', 'error': f"Unexpected error: {e}"})


@app.route('/pitch', methods=['POST'])
def pitch():
    input_val = (request.json or {}).get('input', '').strip()
    if not input_val:
        return jsonify({'error': 'Please enter a URL or business name'}), 400

    job_id = str(uuid.uuid4())
    jobs[job_id] = {'status': 'starting'}

    threading.Thread(target=run_pitch,    args=(job_id, input_val), daemon=True).start()
    threading.Thread(target=_set_timeout, args=(job_id,),           daemon=True).start()
    return jsonify({'job_id': job_id})


# ── SHARED ─────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/status/<job_id>')
def status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(job)


@app.route('/output/<path:filename>')
def serve_output(filename):
    return send_from_directory('output', filename)


if __name__ == '__main__':
    os.makedirs('output', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    app.run(debug=False, port=5000)
