[🇬🇧 English](README.md) | **🇹🇷 Türkçe**

# Raspberry Pi Akıllı Enerji Asistanı

Raspberry Pi için geliştirilmiş, sesle ve el hareketleriyle kontrol edilebilen akıllı ev asistanı. Ev cihazlarını (lamba, TV, su pompası) yönetir, toprak nemini izler, akıllı sulama yapar ve kullanım alışkanlıklarınıza göre hatırlatıcılar sunar — tüm bunları Türkçe sesli komutlar ve el hareketleriyle gerçekleştirir.

## Özellikler

- **Sesli Kontrol** — OpenAI Whisper ile Türkçe sesli komutları tanır (konuşmadan metne)
- **El Hareketiyle Kontrol** — Kamera üzerinden MediaPipe ile OK (onay) ve açık el (iptal) hareketlerini algılar
- **Cihaz Kontrolü** — Lamba, TV ve su pompasını GPIO röle modülleri üzerinden kontrol eder
- **Toprak Nemi İzleme** — Dijital, kapasitif veya ADS1115 analog sensörlerle toprak nemini ölçer
- **Akıllı Sulama** — Toprak nemi belirlenen eşik değerinin altına düştüğünde otomatik sulama yapar
- **Alışkanlık Hatırlatıcıları** — Kullanım alışkanlıklarınızı öğrenir ve uygun zamanlarda önerilerde bulunur
- **Sesli Yanıt** — Piper veya Pico2wave TTS motorlarıyla Türkçe sesli yanıt verir
- **Onay Akışı** — Cihazları kapatmadan önce sesli veya el hareketiyle onay ister
- **Veritabanı Kaydı** — Tüm olayları, sensör verilerini ve ayarları SQLite veritabanında saklar

## Donanım Gereksinimleri

| Bileşen | Bağlantı | Açıklama |
|---------|----------|----------|
| Raspberry Pi (3/4/5) | — | Ana denetleyici |
| Röle Modülü (3 kanallı) | GPIO 17, 22, 27 | Lamba, su pompası, TV kontrolü |
| Toprak Nem Sensörü | GPIO 23 / I2C | Dijital veya analog (ADS1115 ile) |
| USB Mikrofon | USB | Sesli komutlar için |
| USB Kamera | USB (`/dev/video0`) | El hareketi algılama için |
| Su Pompası | Röle üzerinden (GPIO 22) | 5V/12V DC pompa |
| Lamba | Röle üzerinden (GPIO 17) | Röle kontrollü herhangi bir lamba |
| IR Verici (isteğe bağlı) | LIRC | TV IR kontrolü için |

### GPIO Pin Haritası

| Pin (BCM) | Cihaz |
|-----------|-------|
| GPIO 17 | Lamba rölesi |
| GPIO 22 | Su pompası rölesi |
| GPIO 27 | TV rölesi |
| GPIO 23 | Toprak nem sensörü (dijital) |

## Yazılım Gereksinimleri

### Python Paketleri

```
PyQt6
opencv-python
mediapipe
RPi.GPIO
openai-whisper
sounddevice
soundfile
numpy
```

İsteğe bağlı (ADS1115 analog sensör için):
```
adafruit-circuitpython-ads1x15
busio
board
```

### Sistem Araçları (Linux)

- `piper` — Türkçe metin-konuşma motoru
- `aplay` — Ses oynatma
- `pico2wave` — Alternatif TTS motoru (isteğe bağlı)
- `irsend` — LIRC üzerinden IR uzaktan kumanda (isteğe bağlı, TV IR modu için)

## Kurulum

### 1. Projeyi Klonlayın

```bash
cd /home/pi
git clone <depo-adresi> raspi_assistant
cd raspi_assistant
```

### 2. Sanal Ortam Oluşturun

```bash
python3 -m venv venv --system-site-packages
source venv/bin/activate
```

### 3. Python Bağımlılıklarını Kurun

```bash
pip install PyQt6 opencv-python mediapipe RPi.GPIO openai-whisper sounddevice soundfile numpy
```

ADS1115 analog toprak nem sensörü kullanıyorsanız:
```bash
pip install adafruit-circuitpython-ads1x15
```

### 4. Piper TTS Kurulumu

```bash
# Piper'ı kurun: https://github.com/rhasspy/piper
# Türkçe ses modelini indirin:
# tr_TR-fahrettin-medium.onnx
# Şu konuma yerleştirin: /home/pi/piper/tr_TR-fahrettin-medium.onnx
```

### 5. Ayarları Yapılandırın

`config/settings.py` dosyasını düzenleyerek aşağıdaki yolları ve ayarları kendi kurulumunuza göre güncelleyin:

```python
DB_PATH = "/home/pi/raspi_assistant/database/assistant.db"
PIPER_MODEL_PATH = "/home/pi/piper/tr_TR-fahrettin-medium.onnx"
VENV_PYTHON = "/home/pi/raspi_assistant/venv/bin/python3"
WHISPER_SOCKET = "/tmp/whisper_server.sock"
WHISPER_DEVICE_INDEX = 1  # Mikrofon cihaz numaranız
```

### 6. Whisper Sunucusunu Başlatın (İsteğe Bağlı, Önerilir)

Whisper sunucusunu ayrı çalıştırmak, modeli bellekte tutarak daha hızlı tanıma sağlar:

```bash
python whisper/whisper_server.py --model base --lang tr
```

### 7. Uygulamayı Çalıştırın

```bash
python main.py
```

## Proje Yapısı

```
raspi_assistant/
├── main.py                          # Uygulama giriş noktası (PyQt6)
├── command_system.py                # Sesli komut niyet ayrıştırıcı
├── config/
│   └── settings.py                  # Tüm yapılandırılabilir ayarlar
├── core/
│   ├── adc_reader.py                # ADS1115 ADC okuyucu (analog sensör)
│   ├── behavior.py                  # Niyet yürütme mantığı
│   ├── camera.py                    # Kamera yakalama ve hareket yönlendirme
│   ├── gpio_control.py             # GPIO röle kontrolü
│   ├── hand_detector.py            # El hareketi algılama (MediaPipe)
│   ├── habit_reminder.py           # Kullanım örüntüsü analizi ve hatırlatıcılar
│   ├── microphone.py               # Ses girişi işçisi (Whisper)
│   ├── scheduler.py                # Genel görev zamanlayıcı
│   ├── smart_watering.py           # Otomatik sulama mantığı
│   ├── soil_sensor_capacitive.py   # Kapasitif toprak sensörü sürücüsü
│   ├── soil_sensor_digital.py      # Dijital toprak sensörü sürücüsü
│   └── tts.py                      # Metin-konuşma (Piper/Pico)
├── database/
│   ├── db.py                        # SQLite veritabanı sarmalayıcı
│   ├── schema.sql                   # Veritabanı şeması
│   └── assistant.db                 # SQLite veritabanı dosyası
├── models/
│   ├── hand_landmark.onnx           # El işaret noktası ONNX modeli
│   └── hand_landmarker.task         # MediaPipe el işaret noktası
├── ui/
│   ├── main_window.py              # Ana uygulama penceresi
│   └── alerts.py                   # Açılır pencereler (bilgi, onay, uyarı)
├── whisper/
│   ├── whisper_server.py           # Whisper soket sunucusu (kalıcı)
│   ├── whisper_client.py           # Whisper sunucu istemcisi
│   └── whisper_record.py           # Bağımsız kayıt ve çeviri yazım
├── test_lamp.py                     # Lamba röle testi
├── test_microphone.py              # Mikrofon ve Whisper testi
├── test_soil_sensor.py             # Toprak nem sensörü testi
├── test_water_motor.py             # Su pompası testi
└── view_database.py                # Komut satırı veritabanı görüntüleyici
```

## Yapılandırma

Tüm ayarlar `config/settings.py` dosyasındadır:

### Ses Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `VOICE_ASSISTANT_ENABLED` | `True` | Ses girişini etkinleştir/devre dışı bırak |
| `VOICE_POLL_INTERVAL_MS` | `6000` | Ses komutları arası bekleme süresi (ms) |

### Whisper Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `WHISPER_MODEL` | `"base"` | Model boyutu: tiny, base, small, medium, large |
| `WHISPER_DURATION_SEC` | `3.0` | Komut başına kayıt süresi |
| `WHISPER_DEVICE_INDEX` | `1` | Mikrofon cihaz numarası |

### TTS (Metin-Konuşma) Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `TTS_ENABLED` | `True` | Sesli yanıtı etkinleştir/devre dışı bırak |
| `TTS_ENGINE` | `"piper"` | TTS motoru: "piper" veya "pico" |

### Toprak Nem Sensörü Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `SOIL_SENSOR_MODE` | `"digital"` | Sensör tipi: digital, capacitive, ads1115 |
| `SOIL_DRY_THRESHOLD` | `30` | Toprağın kuru sayılacağı nem yüzdesi |
| `SOIL_AUTO_CHECK_ENABLED` | `True` | Periyodik toprak kontrolünü etkinleştir |
| `SOIL_CHECK_INTERVAL_MS` | `300000` | Kontrol aralığı (5 dakika) |

### TV Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `TV_CONTROL_MODE` | `"relay"` | Kontrol modu: "relay" veya "IR" |
| `TV_IR_REMOTE_NAME` | `"samsung_tv"` | LIRC uzaktan kumanda adı (sadece IR modu) |

### Alışkanlık Hatırlatıcı Ayarları

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `HABIT_HISTORY_DAYS` | `7` | Analiz edilecek geçmiş gün sayısı |
| `HABIT_MIN_OCCURRENCES` | `3` | Öneri tetiklemek için gereken minimum olay sayısı |

## Sesli Komutlar

Asistan aşağıdaki Türkçe sesli komutları anlar:

| Komut | İşlem |
|-------|-------|
| "lambayı aç" / "ışığı aç" | Lambayı açar |
| "lambayı kapat" / "ışığı kapat" | Lambayı kapatır |
| "televizyonu aç" / "TV aç" | TV'yi açar |
| "televizyonu kapat" / "TV kapat" | TV'yi kapatır |
| "suyu aç" / "sulama yap" | Sulamayı başlatır |
| "suyu kapat" / "sulamayı durdur" | Sulamayı durdurur |
| "toprak nemi" / "nem ölç" | Toprak nemini kontrol eder |
| "evet" / "tamam" | İşlemi onaylar |
| "hayır" / "iptal" | İşlemi iptal eder |

## El Hareketleri

| Hareket | İşlem |
|---------|-------|
| OK işareti (baş parmak + işaret parmağı daire) | Onay |
| Açık el (tüm parmaklar açık) | İptal |

## Veritabanı

Uygulama üç tablolu bir SQLite veritabanı kullanır:

- **system_logs** — Tüm işlemler için zaman damgası, olay türü ve mesajlar
- **sensor_data** — Zaman damgalı sensör okumaları (toprak nemi vb.)
- **system_settings** — Kalıcı ayarlar için anahtar-değer deposu

Veritabanını komut satırından incelemek için:

```bash
python view_database.py
```

## Test Betikleri

| Betik | Açıklama |
|-------|----------|
| `test_lamp.py` | Lamba rölesini açma/kapama testi |
| `test_water_motor.py` | Su pompasını 5 saniye çalıştırma testi |
| `test_soil_sensor.py` | Toprak nem sensörü okuma; otomatik sulama test modu |
| `test_microphone.py` | Mikrofon girişi ve Whisper çeviriyazım testi |

## Mimari

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│   Mikrofon   │───>│ Whisper STT  │───>│ Komut Ayrıştırıcı│
└─────────────┘    └──────────────┘    └────────┬────────┘
                                                │
┌─────────────┐    ┌──────────────┐             │
│   Kamera     │───>│ El Algılama  │─────────────┤
└─────────────┘    └──────────────┘             │
                                                v
                                       ┌────────────────┐
                                       │  Ana Pencere   │
                                       │  (PyQt6 Arayüz)│
                                       └───────┬────────┘
                                               │
                          ┌────────────────────┼────────────────────┐
                          │                    │                    │
                          v                    v                    v
                   ┌─────────────┐    ┌──────────────┐    ┌──────────────┐
                   │GPIO Kontrolü│    │  Veritabanı  │    │  TTS Motoru  │
                   │ (Lamba/TV/  │    │  (SQLite)    │    │(Piper/Pico)  │
                   │ Pompa/Toprak│    └──────────────┘    └──────────────┘
                   └─────────────┘
```

## Lisans

Bu proje Raspberry Pi üzerinde kişisel/eğitim amaçlı kullanım için geliştirilmiştir.
