import os
import sys
from dotenv import load_dotenv
from cartesia import Cartesia

load_dotenv()

CARTESIA_API_KEY = os.getenv('CARTESIA_API_KEY')

_FALLBACK_MALE   = '47c38ca4-5f35-497b-b1a3-415245fb35e1'  # Daniel
_FALLBACK_FEMALE = 'db6b0ed5-d5d3-463d-ae85-518a07d3c2b4'  # Skylar

MALE_FIRST_NAMES = {
    'Daniel', 'Ronald', 'Archie', 'James', 'John', 'Michael', 'David',
    'Chris', 'Alex', 'Robert', 'William', 'Thomas', 'Mark', 'Paul',
    'George', 'Kevin', 'Brian', 'Eric', 'Jason', 'Ryan', 'Nathan',
    'Adam', 'Sam', 'Liam', 'Noah', 'Oliver', 'Corey', 'Derek',
    'Brandon', 'Tyler', 'Ethan', 'Lucas', 'Mason', 'Logan', 'Aiden',
}

_voice_cache = {'male': _FALLBACK_MALE, 'female': _FALLBACK_FEMALE}


def _load_voices():
    if not CARTESIA_API_KEY:
        return
    try:
        client = Cartesia(api_key=CARTESIA_API_KEY)
        voices = list(client.voices.list())
        found_male = found_female = None
        for v in voices:
            first_name = v.name.split()[0] if v.name else ''
            if not found_male and first_name in MALE_FIRST_NAMES:
                found_male = v.id
            elif not found_female and first_name not in MALE_FIRST_NAMES:
                found_female = v.id
            if found_male and found_female:
                break
        if found_male:
            _voice_cache['male'] = found_male
        if found_female:
            _voice_cache['female'] = found_female
    except Exception:
        pass  # keep hardcoded fallbacks


try:
    _load_voices()
except Exception:
    pass


def pick_voice(business_type, gender='male'):
    male_id   = _voice_cache.get('male',   _FALLBACK_MALE)
    female_id = _voice_cache.get('female', _FALLBACK_FEMALE)
    return male_id if gender == 'male' else female_id


def generate_voice(text, voice_id=None, output_file="output/demo.wav", timeout=45):
    if not CARTESIA_API_KEY:
        raise RuntimeError(
            "CARTESIA_API_KEY is missing. Add it to your .env file."
        )
    if not voice_id:
        voice_id = _voice_cache.get('male', _FALLBACK_MALE)

    os.makedirs("output", exist_ok=True)
    client = Cartesia(api_key=CARTESIA_API_KEY)

    try:
        data = client.tts.bytes(
            model_id="sonic-2",
            transcript=text,
            voice={"mode": "id", "id": voice_id},
            output_format={
                "container": "wav",
                "encoding": "pcm_s16le",
                "sample_rate": 44100,
            },
            timeout=timeout,
        )
    except Exception as e:
        err = str(e)
        if 'voice_not_found' in err or '404' in err:
            raise RuntimeError(
                f"Voice ID '{voice_id}' not found. Update voice IDs in voice.py."
            ) from e
        if 'authentication' in err.lower() or '401' in err or '403' in err:
            raise RuntimeError(
                "Cartesia API authentication failed. Check your CARTESIA_API_KEY."
            ) from e
        if 'timeout' in err.lower():
            raise RuntimeError(
                "Cartesia API timed out. Please try again."
            ) from e
        raise RuntimeError(f"Cartesia API error: {err}") from e

    with open(output_file, 'wb') as f:
        if hasattr(data, '__iter__') and not isinstance(data, (bytes, bytearray)):
            for chunk in data:
                f.write(chunk)
        else:
            f.write(data)

    print(f"Audio saved: {output_file}")
    return output_file


if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "Hello, this is a test demo."
    result = generate_voice(text)
    print(result)
