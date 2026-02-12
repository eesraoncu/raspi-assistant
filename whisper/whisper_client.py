#!/usr/bin/env python3

import argparse
import socket
import json
import tempfile
import numpy as np
import sounddevice as sd
import soundfile as sf
import os
import sys

SOCKET_PATH = "/tmp/whisper_server.sock"

def record_audio(duration: float, device: int, samplerate: float) -> np.ndarray:
    sd.default.device = device
    sd.default.samplerate = samplerate
    sd.default.channels = 1
    
    print(f"Recording {duration:.1f}s from device #{device} @ {samplerate:.0f} Hz...")
    sys.stdout.flush()
    
    audio = sd.rec(int(duration * samplerate), dtype='float32')
    sd.wait()
    
    return np.squeeze(audio)

def save_wav(audio: np.ndarray, samplerate: int, path: str):
    sf.write(path, audio, int(samplerate))
    print(f"Audio written to {path}")
    sys.stdout.flush()

def transcribe_via_server(audio_path: str, socket_path: str = SOCKET_PATH, timeout: int = 30) -> str:
    if not os.path.exists(socket_path):
        raise ConnectionError(f"Whisper server çalışmıyor! Socket bulunamadı: {socket_path}")
    
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client.settimeout(timeout)
    
    try:
        client.connect(socket_path)
        
        request = {"audio_path": audio_path}
        client.sendall(json.dumps(request).encode('utf-8'))
        
        # Cevap al
        data = client.recv(4096).decode('utf-8')
        response = json.loads(data)
        
        if "error" in response:
            raise Exception(response["error"])
        
        return response["text"]
    
    finally:
        client.close()

def main():
    parser = argparse.ArgumentParser(description="Whisper Client - Ses kaydı ve transkripsiyon")
    parser.add_argument("--device", type=int, default=None, help="Ses cihazı index")
    parser.add_argument("--duration", type=float, default=3.0, help="Kayıt süresi (saniye)")
    parser.add_argument("--socket", default=SOCKET_PATH, help="Server socket path")
    
    args = parser.parse_args()
    
    if args.device is None:
        device = sd.default.device[0]
    else:
        device = args.device
    
    info = sd.query_devices(device, 'input')
    samplerate = info['default_samplerate']
    
    audio = record_audio(duration=args.duration, device=device, samplerate=samplerate)
    
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        save_wav(audio, samplerate=int(samplerate), path=tmp.name)
        tmp_path = tmp.name
    
    try:
        print("Transcribing...")
        sys.stdout.flush()
        
        text = transcribe_via_server(tmp_path, args.socket)
        
        print("\nTranscription Result:")
        print("="*40)
        print(text)
        print("="*40)
        
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

if __name__ == "__main__":
    main()
