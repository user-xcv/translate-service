import requests
import json
import time
import pandas as pd
from tqdm import tqdm
import os

# -----------------------------
# Config
# -----------------------------
GITHUB_URL = "https://raw.githubusercontent.com/dwyl/english-words/master/words_dictionary.json"
OUTPUT_FILE = "words_uz.csv"
BATCH_SIZE = 50    # RAM va API limit uchun kichikroq
MAX_RETRY = 3      # Retry xatolikda
GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"  # shu yerga Google Translate API key
TRANSLATE_URL = f"https://translation.googleapis.com/language/translate/v2?key={GOOGLE_API_KEY}"

# -----------------------------
# GitHub faylini olish
# -----------------------------
response = requests.get(GITHUB_URL)
data = response.json()
words = list(data.keys())
print("Birinchi 10 so'z:", words[:10])

# -----------------------------
# Resume support: oldin tarjima qilinganlarni o‘qish
# -----------------------------
if os.path.exists(OUTPUT_FILE):
    df_existing = pd.read_csv(OUTPUT_FILE)
    processed_words = set(df_existing['word'].tolist())
    words_to_process = [w for w in words if w not in processed_words]
    print(f"{len(words_to_process)} so'z qolgan tarjima uchun")
else:
    words_to_process = words
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("word,translation,example_sentence\n")

# -----------------------------
# Batch hosil qilish
# -----------------------------
batches = [words_to_process[i:i+BATCH_SIZE] for i in range(0, len(words_to_process), BATCH_SIZE)]

# -----------------------------
# Batchni tarjima qilish funksiyasi
# -----------------------------
def translate_word(word):
    for attempt in range(MAX_RETRY):
        try:
            payload = {
                "q": f"{word} - make a natural example sentence in Uzbek using this word",
                "source": "en",
                "target": "uz",
                "format": "text"
            }
            r = requests.post(TRANSLATE_URL, json=payload, timeout=30)
            if r.status_code == 200:
                res = r.json()
                translated_text = res['data']['translations'][0]['translatedText']
                # Agar Libre style "—" bo‘lsa ajratish, aks holda example bo‘sh
                if "—" in translated_text:
                    translation, example = translated_text.split("—", 1)
                else:
                    translation, example = translated_text, ""
                return word, translation.strip(), example.strip()
            else:
                print(f"API error {r.status_code}, retry {attempt+1}")
        except Exception as e:
            print(f"Exception: {e}, retry {attempt+1}")
        time.sleep(2)
    return word, "", ""  # agar xatolik bo‘lsa

# -----------------------------
# Barcha batchlarni aylantirish
# -----------------------------
for batch in tqdm(batches):
    results = []
    for w in batch:
        res = translate_word(w)
        results.append(res)
    # CSV ga append qilish
    df = pd.DataFrame(results, columns=['word','translation','example_sentence'])
    df.to_csv(OUTPUT_FILE, mode='a', index=False, header=False, encoding='utf-8')
    time.sleep(1)  # API limit oldini olish

print("✅ Tayyor:", OUTPUT_FILE)