import pandas as pd
from openai import OpenAI
from tqdm import tqdm
import concurrent.futures
import time

# -------------------------
# 1️⃣ OpenAI API kaliti
# -------------------------
client = OpenAI(api_key="YOUR_API_KEY")  # YOUR_API_KEY o'rniga sizning API kalit

# -------------------------
# 2️⃣ Fayllar
# -------------------------
INPUT_FILE = "words_alpha.txt"  # siz yuklagan 430k so'z
OUTPUT_FILE = "words_uz.csv"
BATCH_SIZE = 1000       # har batch 1000 so'z
MAX_WORKERS = 20        # parallel ishchi (tezlikni oshiradi)

# -------------------------
# 3️⃣ So'zlarni o'qish
# -------------------------
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    words = [w.strip() for w in f.readlines()]

# batchlarga bo'lish
batches = [words[i:i+BATCH_SIZE] for i in range(0, len(words), BATCH_SIZE)]

# -------------------------
# 4️⃣ Batchni AI ga yuboradigan funksiya
# -------------------------
def process_batch(batch):
    prompt = f"""
Translate these English words into Uzbek and provide a natural example sentence for each.
Return in CSV format: word,translation,example_sentence

Words:
{', '.join(batch)}
"""
    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )
        return response.output_text
    except Exception as e:
        print("Error:", e)
        return ""

# -------------------------
# 5️⃣ Parallel ishlash
# -------------------------
results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
    for r in tqdm(executor.map(process_batch, batches), total=len(batches)):
        if r:
            results.append(r)
        time.sleep(0.1)  # API blok bo'lmasligi uchun kichik delay

# -------------------------
# 6️⃣ CSV ga yozish
# -------------------------
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(results))

print("✅ Tayyor:", OUTPUT_FILE)