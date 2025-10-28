import pandas as pd
import numpy as np

def explain_analysis_methodology():
    """Analiz metodolojisini detaylı olarak açıklama"""
    
    print("🔍 ANALYSIS METHODOLOGY EXPLANATION")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset: {df.shape[0]:,} satır")
    
    # GEOGRAFİK ANALİZ MANTAĞI
    print(f"\n📍 1. GEOGRAFİK ANALİZ MANTAĞI")
    print("-"*50)
    
    print("🎯 ADIM 1: Veri kaynakları")
    print(f"   • applyUrl sütunu: URL'ler")
    print(f"   • formattedLocation sütunu: Şehir/ülke bilgileri")
    
    # Örnek veri göster
    sample_data = df[['applyUrl', 'formattedLocation']].dropna().head(10)
    print(f"\n📋 ÖRNEK VERİ:")
    for idx, row in sample_data.iterrows():
        url = str(row['applyUrl'])[:50] + "..."
        location = str(row['formattedLocation'])
        print(f"   {location} → {url}")
    
    print(f"\n🎯 ADIM 2: Location parsing mantığı")
    sample_locations = df['formattedLocation'].dropna().head(10)
    print("   Örnek location parsing:")
    for location in sample_locations:
        location_clean = str(location).split(',')[0].strip()
        print(f"   '{location}' → '{location_clean}' (şehir)")
    
    print(f"\n🎯 ADIM 3: ATS detection mantığı")
    ats_detection_rules = {
        'LinkedIn Native': "URL'de 'linkedin.com/job-apply' var mı?",
        'Greenhouse': "URL'de 'greenhouse.io' var mı?", 
        'Ashby': "URL'de 'ashbyhq.com' var mı?"
    }
    
    for ats, rule in ats_detection_rules.items():
        print(f"   • {ats}: {rule}")
    
    # Gerçek hesaplama göster
    print(f"\n📊 GERÇEK HESAPLAMA ÖRNEĞİ:")
    
    # Türkiye için hesaplama
    turkey_data = df[df['formattedLocation'].str.contains('Türkiye', na=False, case=False)]
    turkey_urls = turkey_data['applyUrl'].dropna()
    
    turkey_linkedin = sum(1 for url in turkey_urls if 'linkedin.com/job-apply' in str(url).lower())
    turkey_greenhouse = sum(1 for url in turkey_urls if 'greenhouse.io' in str(url).lower())
    turkey_total = len(turkey_urls)
    
    print(f"   🇹🇷 TÜRKIYE ANALİZİ:")
    print(f"     • Toplam job URL'i: {turkey_total}")
    print(f"     • LinkedIn Native: {turkey_linkedin} (%{(turkey_linkedin/turkey_total)*100:.1f})")
    print(f"     • Greenhouse: {turkey_greenhouse} (%{(turkey_greenhouse/turkey_total)*100:.1f})")
    
    # Istanbul için hesaplama
    istanbul_data = df[df['formattedLocation'].str.contains('Istanbul', na=False, case=False)]
    istanbul_urls = istanbul_data['applyUrl'].dropna()
    
    istanbul_linkedin = sum(1 for url in istanbul_urls if 'linkedin.com/job-apply' in str(url).lower())
    istanbul_total = len(istanbul_urls)
    
    print(f"\n     🏙️ ISTANBUL ANALİZİ:")
    print(f"     • Toplam job URL'i: {istanbul_total}")
    print(f"     • LinkedIn Native: {istanbul_linkedin} (%{(istanbul_linkedin/istanbul_total)*100:.1f})")
    
    # COST ANALİZ MANTAĞI
    print(f"\n💰 2. COST ANALİZ MANTAĞI")
    print("-"*50)
    
    print("🎯 ADIM 1: ATS fiyat tahminleri (Market research)")
    ats_prices = {
        'LinkedIn Native': 0,  # Ücretsiz
        'Greenhouse': 500,     # Aylık enterprise fiyat
        'Ashby': 200,         # Aylık startup fiyat  
        'Lever': 400,         # Aylık fiyat
        'Workable': 100,      # Aylık fiyat
        'BambooHR': 150,      # Aylık fiyat
        'Direct Career Page': 50  # Hosting/maintenance
    }
    
    print("   💳 ATS MONTHLY PRICING (Market estimates):")
    for ats, price in ats_prices.items():
        print(f"     • {ats}: ${price}/month per company")
    
    print(f"\n🎯 ADIM 2: Usage count hesaplama")
    total_urls = df['applyUrl'].notna().sum()
    
    usage_counts = {}
    for ats, price in ats_prices.items():
        count = 0
        
        for url in df['applyUrl'].dropna():
            url_str = str(url).lower()
            
            if ats == 'LinkedIn Native' and 'linkedin.com/job-apply' in url_str:
                count += 1
            elif ats == 'Greenhouse' and 'greenhouse.io' in url_str:
                count += 1
            elif ats == 'Ashby' and 'ashbyhq.com' in url_str:
                count += 1
            elif ats == 'Lever' and 'lever.co' in url_str:
                count += 1
            elif ats == 'Workable' and 'workable.com' in url_str:
                count += 1
            elif ats == 'BambooHR' and 'bamboohr.com' in url_str:
                count += 1
            elif ats == 'Direct Career Page' and any(x in url_str for x in ['/careers', '/jobs']):
                count += 1
        
        usage_counts[ats] = count
    
    print("   📊 ACTUAL USAGE COUNTS:")
    for ats, count in usage_counts.items():
        pct = (count / total_urls) * 100
        print(f"     • {ats}: {count:,} jobs (%{pct:.1f})")
    
    print(f"\n🎯 ADIM 3: Total cost calculation")
    total_monthly_cost = 0
    
    print("   💰 MONTHLY COST BREAKDOWN:")
    for ats in ats_prices.keys():
        usage = usage_counts.get(ats, 0)
        price = ats_prices[ats]
        monthly_cost = usage * price
        total_monthly_cost += monthly_cost
        
        if usage > 0:
            print(f"     • {ats}: {usage} × ${price} = ${monthly_cost:,}")
    
    print(f"\n   📊 TOTAL ESTIMATED MONTHLY COST: ${total_monthly_cost:,}")
    print(f"   📊 AVERAGE COST PER JOB: ${total_monthly_cost/total_urls:.0f}")
    
    # ANALİZ LİMİTASYONLARI
    print(f"\n⚠️ 3. ANALİZ LİMİTASYONLARI VE VARSAYIMLAR")
    print("-"*50)
    
    limitations = [
        "🔸 ATS fiyatları market araştırmasına dayalı TAHMİN",
        "🔸 Her company'nin tek ATS kullandığı varsayımı",
        "🔸 URL pattern matching ile ATS detection",
        "🔸 Location parsing basit string splitting",
        "🔸 Enterprise vs startup pricing farkı yok",
        "🔸 Volume discounts hesaba katılmamış",
        "🔸 Actual subscription costs değil, list prices"
    ]
    
    for limitation in limitations:
        print(f"   {limitation}")
    
    # DOĞRULAMA ÖNERİLERİ
    print(f"\n✅ 4. DOĞRULAMA ÖNERİLERİ")
    print("-"*50)
    
    validations = [
        "🔍 ATS vendor'lardan gerçek fiyat bilgisi al",
        "📊 Sample companies ile manual verification yap",
        "🌍 Geographic distribution'ı LinkedIn data ile karşılaştır",
        "💰 ROI hesapları için real customer data kullan",
        "🎯 Industry segmentation ekle (fintech vs retail)",
        "📈 Company size correlation ile cross-validate"
    ]
    
    for validation in validations:
        print(f"   {validation}")
    
    print(f"\n🎯 ÖZET: Analiz mantığı sağlam ama TAHMİN bazlı!")
    print(f"Business intelligence için değerli, ama kesin rakamlar değil.")
    
    return df

if __name__ == "__main__":
    result = explain_analysis_methodology() 