import os
import json
import subprocess
import sys
import datetime
import llm_provider

def install(*packages):
    """Gerekli paketleri sessizce kurar."""
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
        except Exception as e:
            print(f"'{package}' yüklenirken hata oluştu: {e}")

try:
    from pytrends.request import TrendReq
except ImportError:
    print("pytrends ve pandas yükleniyor...")
    install("pytrends", "pandas")
    from pytrends.request import TrendReq

try:
    from duckduckgo_search import DDGS
except ImportError:
    print("duckduckgo-search yükleniyor...")
    install("duckduckgo-search")
    from duckduckgo_search import DDGS

def get_top_trend(geo='TR'):
    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 1. Google Trends'ten popüler aramalar çekiliyor ({geo})...")
    pytrends = TrendReq(hl='tr-TR', tz=-120)
    trending_searches_df = pytrends.trending_searches(pn='turkey')
    top_trend = trending_searches_df.iloc[0, 0]
    print(f"🔥 Günün Trendi Bulundu: {top_trend}")
    return top_trend

def fetch_news_for_trend(trend_keyword):
    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 2. '{trend_keyword}' için güncel haberler aranıyor...")
    news_text = ""
    with DDGS() as ddgs:
        results = list(ddgs.news(trend_keyword, region='tr-tr', safesearch='off', timelimit='d', max_results=3))
        
    if not results:
        with DDGS() as ddgs:
            results = list(ddgs.text(trend_keyword, region='tr-tr', safesearch='off', timelimit='d', max_results=3))
            
    if not results:
        return "Bu konu hakkında güncel haber bulunamadı."
        
    for idx, r in enumerate(results, 1):
        news_text += f"{idx}. Başlık: {r.get('title', '')}\nÖzet: {r.get('body', '')}\nKaynak: {r.get('source', '')}\n---\n"
        
    print(f"✅ {len(results)} adet haber verisi başarıyla çekildi.")
    return news_text

def generate_event_topic(trend: str, news_data: str) -> dict:
    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 3. LLM ile Olay/Konu şablonu oluşturuluyor...")

    prompt = f"""
    Sen "Otonom Medya Ajansı"nın İstihbarat ve Analiz ajanıısın.
    Görevin: Verilen Google Trend verisi ve güncel haberleri analiz ederek, bu konu hakkında
    kısa, nesnel, bilgi odaklı bir "Olay/Konu" JSON'ı üretmektir.
    VİDEO SAHNESİ VEYA OYUNCU REPLİĞİ YAZMA. Sadece gerçekte ne olduğunu, kritik noktalarını ve neden trend olduğunu özetle.

    Trend Kelimesi: {trend}
    Haber Verileri (Sadece buradaki gerçekleri kullan, uydurma): 
    {news_data}

    Lütfen aşağıdaki JSON formatına SIKI SIKIYA uyumlu bir çıktı üret:
    {{
        "trend_keyword": "{trend}",
        "event_title": "Olayın dikkat çekici, haber niteliğinde bir başlığı",
        "event_summary": "Olayın ne olduğu hakkındaki 2-3 cümlelik çok net ve nesnel bir özet",
        "why_is_it_trending": "İnsanların veya medyanın neden şu an bunu konuştuğu",
        "key_facts": [
            "Madde 1: Olaydan somut bir detay veya sayısal veri",
            "Madde 2: Bir diğer kesin önemli bilgi",
            "Madde 3: İlgili kişi, yer veya ortaya çıkan sonuç"
        ],
        "sentiment": "Olayın genel havası (Ör: Trajik, Şaşırtıcı, Kutlama, Tartışmalı)"
    }}
    (Çıktı Markdown formatıyla (```json) sarmalanmamalıdır, SADECE ayrıştırılabilir saf JSON döndür.)
    """

    res_text = llm_provider.generate_json(prompt, temperature=0.3)
    return json.loads(res_text)

if __name__ == "__main__":
    try:
        trend = get_top_trend(geo='TR')
        news_data = fetch_news_for_trend(trend)
        event_json = generate_event_topic(trend, news_data)
        
        output_file = "event_topic_output.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(event_json, f, ensure_ascii=False, indent=4)
        
        print(f"\n🚀 SÜREÇ TAMAMLANDI!")
        print(f"✅ Olay şablonu '{output_file}' adlı dosyaya kaydedildi.")
        print("\n--- ÖNİZLEME (JSON) ---")
        print(json.dumps(event_json, ensure_ascii=False, indent=2))
        print("-----------------------")
        
    except Exception as e:
        print(f"\nBİR HATA OLUŞTU: {e}")
