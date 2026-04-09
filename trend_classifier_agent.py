2import os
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

def fetch_top_trends(geo='TR', count=10):
    """Google Trends üzerinden anlık/günlük en popüler aramaları liste halinde çeker."""
    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 1. Google Trends'ten en popüler aramalar çekiliyor ({geo})...")
    pytrends = TrendReq(hl='tr-TR', tz=-120)
    
    trending_searches_df = pytrends.trending_searches(pn='turkey')
    trends_list = trending_searches_df[0].tolist()[:count]
    
    if not trends_list:
         print("Trend bulunamadı.")
         sys.exit(1)
         
    print(f"✅ {len(trends_list)} adet trend başarıyla çekildi.")
    return trends_list

def classify_trends(trends_list: list) -> dict:
    """LLM_Provider sınıfını kullanarak trendleri sınıflandırır ve viral potansiyeli en yüksek olanı seçer."""
    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 2. Trend Sınıflandırma Ajanı (Classifier) analiz yapıyor...")

    prompt = f"""
    Sen "Otonom Medya Ajansı"nın Sinyal, Yönlendirme ve Karar (Router) ajanısın. 
    Aşağıda Google Trends üzerinden anlık olarak çekilmiş en popüler arama kelimeleri bulunuyor.
    Görevin: Bu trendleri analiz etmek, kategorize etmek (Örn: Spor, Siyaset, Magazin, Teknoloji vb.) ve
    Dikey Kısa Video ("Shorts") formatında "viral olma potansiyeli" en yüksek olan konuyu otonom olarak seçmektir.

    Gelen Trendler:
    {json.dumps(trends_list, ensure_ascii=False)}

    Aşağıdaki JSON formatına TAM UYUMLU bir çıktı üret:
    {{
        "analyzed_trends": [
            {{
                "trend": "...",
                "category": "...",
                "viral_potential_score": 9,
                "reason": "Bu kelimenin neden viral olabileceği hakkında analiz"
            }}
        ],
        "recommended_trend": {{
            "trend": "...",
            "reason_for_selection": "Neden bunu seçtin?"
        }}
    }}
    (Çıktı tamamen saf JSON olmalıdır, asla Markdown (```json) ile sarmalama!)
    """

    res_text = llm_provider.generate_json(prompt, temperature=0.3)
    return json.loads(res_text)

if __name__ == "__main__":
    try:
        trends = fetch_top_trends(geo='TR', count=10)
        
        print("\n--- ÇEKİLEN HAM TRENDLER ---")
        for i, t in enumerate(trends, 1):
            print(f"{i}. {t}")
            
        classification_result = classify_trends(trends)
        
        output_file = "classified_trends.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(classification_result, f, ensure_ascii=False, indent=4)
            
        print(f"\n🚀 TESPİT SÜRECİ TAMAMLANDI!")
        print(f"✅ Rapor '{output_file}' adlı dosyaya kaydedildi.")
        
        rec = classification_result.get("recommended_trend", {})
        print("\n--- AJANIN SEÇTİĞİ EN İYİ TREND ---")
        print(f"👉 KONU: {rec.get('trend')}")
        print(f"👉 NEDEN: {rec.get('reason_for_selection')}")
        print("-----------------------------------")
        
    except Exception as e:
        print(f"\nBİR HATA OLUŞTU: {e}")
