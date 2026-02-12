#!/usr/bin/env python3

import argparse
import socket
import json
import whisper
import os
import sys

class WhisperServer:
    def __init__(self, model_name: str, language: str = None, socket_path: str = "/tmp/whisper_server.sock"):
        print(f"[SERVER] Whisper model '{model_name}' yükleniyor...")
        print(f"[SERVER] Bu işlem 15-20 saniye sürebilir, lütfen bekleyin...")
        sys.stdout.flush()
        
        self.model = whisper.load_model(model_name)
        print(f"[SERVER] ? Model yüklendi!")
        
        self.language = language
        self.socket_path = socket_path
        
        if os.path.exists(self.socket_path):
            os.unlink(self.socket_path)
    
    def transcribe_audio(self, audio_path: str) -> str:
        """Transkripsiyon yap (model zaten bellekte!)"""
        opts = {}
        if self.language:
            opts["language"] = self.language
            opts["task"] = "transcribe"
        
        result = self.model.transcribe(audio_path, **opts)
        return result["text"].strip()
    
    def run(self):
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(self.socket_path)
        server.listen(1)
        print(f"[SERVER] ?? Dinleniyor: {self.socket_path}")
        print(f"[SERVER] Dil: {self.language}")
        print(f"[SERVER] İstekleri kabul etmeye hazır!")
        print(f"[SERVER] Durdurmak için: Ctrl+C\n")
        sys.stdout.flush()
        
        while True:
            try:
                conn, _ = server.accept()
                
                # Audio path'i al
                data = conn.recv(4096).decode('utf-8')
                request = json.loads(data)
                audio_path = request.get("audio_path")
                
                if not audio_path or not os.path.exists(audio_path):
                    response = {"error": "Invalid audio path"}
                    print(f"[SERVER] ? Hatalı audio path: {audio_path}")
                else:
                    print(f"[SERVER] ?? Transkripsiyon başlıyor...")
                    sys.stdout.flush()
                    
                    import time
                    start = time.time()
                    
                    text = self.transcribe_audio(audio_path)
                    
                    elapsed = time.time() - start
                    print(f"[SERVER] ? Tamamlandı ({elapsed:.2f}s): '{text}'\n")
                    sys.stdout.flush()
                    
                    response = {"text": text}
                
                conn.sendall(json.dumps(response).encode('utf-8'))
                conn.close()
                
            except KeyboardInterrupt:
                print("\n[SERVER] Kapatılıyor...")
                break
            except Exception as e:
                print(f"[SERVER] ? Hata: {e}")
                import traceback
                traceback.print_exc()
                try:
                    response = {"error": str(e)}
                    conn.sendall(json.dumps(response).encode('utf-8'))
                    conn.close()
                except:
                    pass
        
        server.close()
        if os.path.exists(self.socket_path):
            os.unlink(self.socket_path)
def main():
    parser = argparse.ArgumentParser(description="Whisper Server - Model bellekte kalır")
    parser.add_argument("--model", default="base", help="Whisper model (tiny, base, small, medium)")
    parser.add_argument("--lang", default="tr", help="Dil kodu (tr, en, vb.)")
    parser.add_argument("--socket", default="/tmp/whisper_server.sock", help="Unix socket path")
    
    args = parser.parse_args()
    
    server = WhisperServer(
        model_name=args.model,
        language=args.lang,
        socket_path=args.socket
    )
    server.run()

if __name__ == "__main__":
    main()
