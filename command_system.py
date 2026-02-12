import difflib


INTENTS = {
    "TV_ON": [
        "televizyonu aç", "tv aç", "tv yi aç", "tv'yi aç", "tv açar mısın"
    ],
    "TV_OFF": [
        "televizyonu kapat", "tv kapat", "tv yi kapat", "tv'yi kapat", "tv kapatır mısın"
    ],
    "LAMP_ON": [
        "lambayı aç", "ışığı aç", "lamba aç", "ışık aç"
    ],
    "LAMP_OFF": [
        "lambayı kapat", "ışığı kapat", "lamba kapat", "ışık kapat"
    ],
    "WATER_ON": [
        "sulamayı başlat", "bitkileri sula", "çiçekleri sula", "sula", "sulamayı aç"
    ],
    "WATER_OFF": [
        "sulamayı durdur", "sulamayı kapat", "sulamayı kes", "sulamayı durdurur musun"
    ],
    "SOIL_MOISTURE": [
        "toprak nemini ölç", "nem ölç", "toprağı ölç", "toprak nemi"
    ],
}

YES_WORDS = ["evet", "tabii", "olur", "tamam", "yap", "onaylıyorum"]
NO_WORDS  = ["hayır", "yok", "istemiyorum", "hayir", "iptal"]



def similarity(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()



def parse_intent(text):
    if text is None:
        return None

    text = text.lower().strip()


    if any(word in text for word in YES_WORDS):
        return "YES"
    if any(word in text for word in NO_WORDS):
        return "NO"

   
    best_intent = None
    best_score = 0

    for intent, patterns in INTENTS.items():
        for sample in patterns:
            score = similarity(text, sample.lower())
            if score > best_score:
                best_score = score
                best_intent = intent

    
    if best_score < 0.55:
        return None

    return best_intent




def handle_intent(intent):
    if intent is None:
        return "Komut anlaşılamadı."

    if intent == "TV_ON":
        return "Televizyon açılıyor..."
    if intent == "TV_OFF":
        return "Televizyon kapatılıyor..."

    if intent == "LAMP_ON":
        return "Lamba açılıyor..."
    if intent == "LAMP_OFF":
        return "Lamba kapatılıyor..."

    if intent == "WATER_ON":
        return "Sulama başlatılıyor..."
    if intent == "WATER_OFF":
        return "Sulama durduruluyor..."

    if intent == "SOIL_MOISTURE":
        return "Toprak nemi ölçülüyor..."

    if intent == "YES":
        return "Evet cevabı algılandı."
    if intent == "NO":
        return "Hayır cevabı algılandı."

    return "Bilinmeyen komut."


if __name__ == "__main__":
    while True:
        raw = input("\nSöylenen cümle: ")
        intent = parse_intent(raw)
        result = handle_intent(intent)

        print("INTENT ->", intent)
        print("SONUÇ ->", result)
