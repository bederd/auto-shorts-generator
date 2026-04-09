import os
import json
import subprocess
import sys

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])

# Bağımlılıkları kontrol et ve kur
try:
    from google import genai
    from google.genai import types
except ImportError:
    print("google-genai modülü bulunamadı, yükleniyor...")
    install("google-genai")
    from google import genai
    from google.genai import types

try:
    import dotenv
    from dotenv import load_dotenv
except ImportError:
    print("python-dotenv modülü bulunamadı, yükleniyor...")
    install("python-dotenv")
    from dotenv import load_dotenv

# .env dosyasını yükle (varsa)
load_dotenv()

def generate_video_template(topic: str, raw_data: str = "") -> dict:
    """
    Verilen konuya göre esnek bir video şablonu (JSON) üretir.
    Sıfır halüsinasyon kuralına uygun olarak sadece verilen raw_data'yı kullanır 
    (raw_data yoksa konuya bağlı kalır).
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("HATA: Lütfen ortam değişkenlerine veya çalışma dizinindeki .env dosyasına GEMINI_API_KEY ekleyin.")
        print("Örnek: GEMINI_API_KEY=AIzaSy...")
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Sen, "Otonom Medya Ajansı" sistemi için bir 'Şablon Doldurucu Ajan'sın.
    Görevin: Verilen konu veya haberi analiz edip, dikey format (Shorts/Reels/TikTok) bir video için
    sahne sahne JSON formatında detaylı bir üretim şablonu oluşturmaktır. Gerçek dışı bilgi (halüsinasyon) ekleme.
    Verilen bilgilere sağdık kalarak, dikkat çekici (hook barındıran) ve izleyici tutma (retention) odaklı bir senaryo yaz.

    Konu: {topic}
    Ek Veri (varsa): {raw_data}

    Lütfen aşağıdaki JSON formatına SIKI SIKIYA uyumlu bir çıktı üret:
    {{
        "video_title": "Videonun Başlığı (Çarpıcı olmalı)",
        "topic": "{topic}",
        "background_music_mood": "Müzik türü (ör. suspense, upbeat, dramatic, lo-fi)",
        "scenes": [
            {{
                "scene_number": 1,
                "narration_text": "Dış sesin okuyacağı Türkçe metin (İlk sahne hook olmalı)",
                "visual_search_keyword": "Arka planda kullanılacak stok video/görsel için İNGİLİZCE tek veya iki kelimelik arama sorgusu (ör: 'dark forest', 'hacker desk')",
                "text_overlay": "Ekrana basılacak büyük altbant veya dikkat çekici kısa metin (ör: BÜYÜK ŞOK!)",
                "sound_effect": "Kullanılacak vurgu efekti türü (ör: whoosh, boom, heartbeat. İstenmiyorsa boş bırak)"
            }}
        ]
    }}
    
    (Çıktı sadece ayrıştırılabilir bir JSON objesi olmalıdır. Kesinlikle Markdown kodu (```json vb) içermemelidir!)
    """

    print(f"'{topic}' konusu için AI ajanı JSON video şablonunu oluşturuyor...")
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.7,
        ),
    )
    
    return json.loads(response.text)

if __name__ == "__main__":
    # Test amaçlı varsayılan bir konu ve sahte haber verisi
    test_topic = "Yapay Zeka Video Üretimi"
    test_data = "Google ve OpenAI yeni modellerini duyurdu. Artık metinden anında yüksek çözünürlüklü ve düzenlenebilir videolar üretilebiliyor. Hollywood stüdyolarının bu teknoloji yüzünden endişeli olduğu söyleniyor."
    
    try:
        template_json = generate_video_template(test_topic, test_data)
        output_file = "video_template_output.json"
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(template_json, f, ensure_ascii=False, indent=4)
        
        print(f"\n✅ Başarılı! JSON şablonu '{output_file}' adlı dosyaya kaydedildi.")
        print("\n--- ÖNİZLEME ---")
        print(json.dumps(template_json, ensure_ascii=False, indent=2))
        print("----------------")
        
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
