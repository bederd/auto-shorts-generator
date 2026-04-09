import os
import sys
import subprocess

def install(package):
    """Gerekli paketleri sessizce kurar."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
    except Exception as e:
        print(f"'{package}' yüklenirken hata oluştu: {e}")

# Dötenv her halükarda lazım
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    install("python-dotenv")
    from dotenv import load_dotenv
    load_dotenv()

def generate_json(prompt: str, temperature: float = 0.4) -> str:
    """
    Verilen prompt'u çalıştırıp LLM ağından JSON formatında metin döndürür.
    Sistem önce OPENAI_API_KEY arar. Bulamazsa GEMINI_API_KEY'e geçer.
    """
    
    # 1. Öncelik: OpenAI API (ChatGPT)
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key:
        try:
            import openai
        except ImportError:
            print("openai kütüphanesi yükleniyor...")
            install("openai")
            import openai
            
        print("🤖 LLM Sağlayıcısı: OpenAI (ChatGPT) kullanılıyor...")
        client = openai.OpenAI(api_key=openai_key)
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini", # Hızlı ve uygun maliyetli yapısal veri modeli
                messages=[
                    {"role": "system", "content": "You are a helpful data analyst. You must output only strict, valid JSON. Do not use markdown like ```json, just output the raw JSON string."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ OpenAI API Hatası: {e}")
            print("NOT: ChatGPT Plus (web) üyeliği ile OpenAI Geliştirici API hesabı farklıdır.")
            print("Lütfen platform.openai.com üzerinden kredisi olan bir API anahtarı sağladığınızdan emin olun.")
            sys.exit(1)

    # 2. Öncelik: Google Gemini API (Ücretsiz limitleri var)
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        try:
            from google import genai
            from google.genai import types
        except ImportError:
            print("google-genai kütüphanesi yükleniyor...")
            install("google-genai")
            from google import genai
            from google.genai import types
            
        print("🤖 LLM Sağlayıcısı: Google Gemini kullanılıyor...")
        client = genai.Client(api_key=gemini_key)
        
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=temperature,
                ),
            )
            return response.text
        except Exception as e:
            print(f"❌ Gemini API Hatası: {e}")
            sys.exit(1)

    # İkisi de yoksa
    print("HATA: Lütfen projedeki .env dosyasına OPENAI_API_KEY veya GEMINI_API_KEY ortam değişkenlerinden en az birini ekleyin.")
    sys.exit(1)
