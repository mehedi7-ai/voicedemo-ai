import requests
import os
import sys
from dotenv import load_dotenv

load_dotenv()

ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY')

VOICES = {
    'professional_male': '21m00Tcm4TlvDq8ikWAM',
    'friendly_female': 'EXAVITQu4vr4xnSDxMaL',
    'confident_male': 'TxGEqnHWrfWFTfGW9XjX',
    'warm_female': 'ThT5KcBeYPX3keUQqHPh'
}

def pick_voice(business_type):
    business_type = business_type.lower()
    if any(word in business_type for word in ['law', 'finance', 'bank', 'consult']):
        return VOICES['professional_male']
    elif any(word in business_type for word in ['health', 'care', 'beauty', 'spa']):
        return VOICES['warm_female']
    elif any(word in business_type for word in ['tech', 'software', 'digital']):
        return VOICES['confident_male']
    else:
        return VOICES['friendly_female']

def generate_voice(text, voice_id=None, output_file="output/demo.mp3"):
    if not voice_id:
        voice_id = VOICES['friendly_female']
    
    os.makedirs("output", exist_ok=True)
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    data = {
        "text": text,
        "model_id": "eleven_turbo_v2_5",
        "voice_settings": {
            "stability": 0.6,
            "similarity_boost": 0.7
        }
    }
    
    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 200:
        with open(output_file, 'wb') as f:
            f.write(response.content)
        print(f"✅ Audio saved: {output_file}")
        return output_file
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return None

if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "Hello, this is a test demo."
    result = generate_voice(text)
    print(result)