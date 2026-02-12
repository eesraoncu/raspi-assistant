import subprocess
from config.settings import (
    TTS_ENGINE,
    PIPER_MODEL_PATH,
    PIPER_SPEAKER_ID,
    PICO_VOICE,
)


def speak(text: str):
    try:
        if TTS_ENGINE == "piper":
            _speak_with_piper(text)
        else:
            _speak_with_pico(text)
    except Exception as exc:
        print("TTS hata:", exc)


def _speak_with_pico(text: str):
    subprocess.run(
        ["pico2wave", "-l", PICO_VOICE, "-w", "tts.wav", text],
        check=True,
    )
    subprocess.run(["aplay", "tts.wav"], check=True)


def _speak_with_piper(text: str):
    process = subprocess.Popen(
        [
            "piper",
            "--model",
            PIPER_MODEL_PATH,
            "--speaker",
            str(PIPER_SPEAKER_ID),
            "--output_file",
            "tts.wav",
        ],
        stdin=subprocess.PIPE,
    )
    process.communicate(text.encode("utf-8"), timeout=20)
    process.wait(timeout=20)
    subprocess.run(["aplay", "tts.wav"], check=True)
