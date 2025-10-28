import pandas as pd
import numpy as np
import re
from collections import Counter

def extract_country_city_smart():
    """Akıllı ülke ve şehir çıkarma algoritması"""
    
    print("🎯 AKILLI ÜLKE VE ŞEHİR EXTRACTION")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_location_fixed_only.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # Yeni sütunları başlat
    df['extracted_country'] = None
    df['extracted_city'] = None
    
    # STRATEGY 1: formattedLocation'dan extract (EN GÜÇLÜ KAYNAK)
    print(f"\n🔍 STRATEGY 1: formattedLocation Analysis")
    print("-"*60)
    
    country_mapping = {
        'türkiye': 'Turkey',
        'turkey': 'Turkey',
        'tr': 'Turkey',
        'emea': 'EMEA',
        'mena': 'MENA', 
        'middle east': 'Middle East',
        'eurasia': 'Eurasia'
    }
    
    turkish_cities = [
        'istanbul', 'ankara', 'izmir', 'bursa', 'antalya', 'adana', 'konya', 
        'gaziantep', 'kayseri', 'mersin', 'eskişehir', 'diyarbakır', 'samsun',
        'denizli', 'şanlıurfa', 'adapazarı', 'malatya', 'erzurum', 'van',
        'batman', 'elazığ', 'erzincan', 'tokat', 'çorum', 'kırıkkale',
        'afyon', 'isparta', 'bolu', 'düzce', 'zonguldak', 'bartın',
        'karabük', 'sinop', 'kastamonu', 'çankırı', 'kırşehir', 'nevşehir',
        'aksaray', 'niğde', 'karaman', 'konya', 'antalya', 'burdur',
        'muğla', 'aydın', 'manisa', 'uşak', 'kütahya', 'bilecik',
        'sakarya', 'bolu', 'düzce', 'yalova', 'tekirdağ', 'kırklareli',
        'edirne', 'çanakkale', 'balıkesir'
    ]
    
    # İlk geçiş: formattedLocation'dan extract
    strategy1_country = 0
    strategy1_city = 0
    
    for idx, row in df.iterrows():
        formatted_loc = str(row['formattedLocation']).lower().strip()
        
        if pd.isna(row['formattedLocation']):
            continue
            
        # Ülke extraction
        for key, country in country_mapping.items():
            if key in formatted_loc:
                df.at[idx, 'extracted_country'] = country
                strategy1_country += 1
                break
        
        # Şehir extraction (Türkiye için)
        if 'türkiye' in formatted_loc or 'turkey' in formatted_loc:
            # Pattern: "Şehir, Türkiye" veya "Şehir"
            parts = [p.strip() for p in formatted_loc.split(',')]
            if len(parts) >= 2:
                potential_city = parts[0]
                # Türk şehirlerini kontrol et
                for city in turkish_cities:
                    if city in potential_city:
                        df.at[idx, 'extracted_city'] = potential_city.title()
                        strategy1_city += 1
                        break
    
    print(f"✅ Strategy 1 Results:")
    print(f"   • Ülke extracted: {strategy1_country:,} kayıt")
    print(f"   • Şehir extracted: {strategy1_city:,} kayıt")
    
    # STRATEGY 2: Company Address'ten tamamlama
    print(f"\n🏢 STRATEGY 2: Company Address Completion")
    print("-"*60)
    
    strategy2_country = 0
    strategy2_city = 0
    
    # Ülke kodları mapping
    country_code_mapping = {
        'us': 'United States', 'usa': 'United States',
        'gb': 'United Kingdom', 'uk': 'United Kingdom',
        'de': 'Germany', 'fr': 'France', 'it': 'Italy',
        'es': 'Spain', 'nl': 'Netherlands', 'be': 'Belgium',
        'ch': 'Switzerland', 'at': 'Austria', 'se': 'Sweden',
        'dk': 'Denmark', 'no': 'Norway', 'fi': 'Finland',
        'ie': 'Ireland', 'pt': 'Portugal', 'tr': 'Turkey',
        'ae': 'UAE', 'sg': 'Singapore', 'ca': 'Canada',
        'au': 'Australia', 'nz': 'New Zealand', 'za': 'South Africa'
    }
    
    for idx, row in df.iterrows():
        # Sadece boş olanları tamamla
        if pd.isna(row['extracted_country']):
            # addressCountry'den al
            addr_country = str(row.get('company/companyAddress/addressCountry', '')).lower().strip()
            if addr_country in country_code_mapping:
                df.at[idx, 'extracted_country'] = country_code_mapping[addr_country]
                strategy2_country += 1
        
        if pd.isna(row['extracted_city']):
            # addressLocality'den al
            addr_locality = str(row.get('company/companyAddress/addressLocality', '')).strip()
            if addr_locality and addr_locality != 'nan' and len(addr_locality) > 2:
                df.at[idx, 'extracted_city'] = addr_locality.title()
                strategy2_city += 1
    
    print(f"✅ Strategy 2 Results:")
    print(f"   • Ülke completed: {strategy2_country:,} kayıt")
    print(f"   • Şehir completed: {strategy2_city:,} kayıt")
    
    # STRATEGY 3: Akıllı pattern matching
    print(f"\n🧠 STRATEGY 3: Smart Pattern Matching")
    print("-"*60)
    
    strategy3_country = 0
    strategy3_city = 0
    
    # Bilinen şehir-ülke eşleştirmeleri
    city_country_mapping = {
        'london': 'United Kingdom', 'manchester': 'United Kingdom', 'birmingham': 'United Kingdom',
        'paris': 'France', 'lyon': 'France', 'marseille': 'France',
        'berlin': 'Germany', 'munich': 'Germany', 'hamburg': 'Germany',
        'madrid': 'Spain', 'barcelona': 'Spain', 'valencia': 'Spain',
        'rome': 'Italy', 'milan': 'Italy', 'naples': 'Italy',
        'amsterdam': 'Netherlands', 'rotterdam': 'Netherlands',
        'brussels': 'Belgium', 'antwerp': 'Belgium',
        'zurich': 'Switzerland', 'geneva': 'Switzerland',
        'vienna': 'Austria', 'salzburg': 'Austria',
        'stockholm': 'Sweden', 'gothenburg': 'Sweden',
        'copenhagen': 'Denmark', 'aarhus': 'Denmark',
        'oslo': 'Norway', 'bergen': 'Norway',
        'helsinki': 'Finland', 'tampere': 'Finland',
        'dublin': 'Ireland', 'cork': 'Ireland',
        'lisbon': 'Portugal', 'porto': 'Portugal',
        'dubai': 'UAE', 'abu dhabi': 'UAE',
        'singapore': 'Singapore',
        'toronto': 'Canada', 'vancouver': 'Canada', 'montreal': 'Canada',
        'sydney': 'Australia', 'melbourne': 'Australia',
        'auckland': 'New Zealand', 'wellington': 'New Zealand',
        'cape town': 'South Africa', 'johannesburg': 'South Africa',
        'new york': 'United States', 'los angeles': 'United States', 
        'san francisco': 'United States', 'chicago': 'United States',
        'boston': 'United States', 'seattle': 'United States',
        'miami': 'United States', 'austin': 'United States'
    }
    
    for idx, row in df.iterrows():
        if pd.isna(row['extracted_country']) or pd.isna(row['extracted_city']):
            # Tüm location sütunlarını birleştir
            location_texts = [
                str(row.get('formattedLocation', '')),
                str(row.get('company/companyAddress/addressLocality', '')),
                str(row.get('company/companyAddress/addressRegion', '')),
                str(row.get('company/companyAddress/streetAddress', ''))
            ]
            
            combined_text = ' '.join(location_texts).lower()
            
            for city, country in city_country_mapping.items():
                if city in combined_text:
                    if pd.isna(row['extracted_country']):
                        df.at[idx, 'extracted_country'] = country
                        strategy3_country += 1
                    if pd.isna(row['extracted_city']):
                        df.at[idx, 'extracted_city'] = city.title()
                        strategy3_city += 1
                    break
    
    print(f"✅ Strategy 3 Results:")
    print(f"   • Ülke pattern matched: {strategy3_country:,} kayıt")
    print(f"   • Şehir pattern matched: {strategy3_city:,} kayıt")
    
    # FINAL STATISTICS
    print(f"\n📊 TOPLAM SONUÇLAR")
    print("="*80)
    
    country_filled = df['extracted_country'].notna().sum()
    city_filled = df['extracted_city'].notna().sum()
    country_pct = (country_filled / len(df)) * 100
    city_pct = (city_filled / len(df)) * 100
    
    print(f"🌍 EXTRACTED COUNTRY:")
    print(f"   • Dolu kayıt: {country_filled:,} / {len(df):,} (%{country_pct:.1f})")
    print(f"   • Boş kayıt: {len(df) - country_filled:,} (%{100-country_pct:.1f})")
    print(f"   • Benzersiz ülke: {df['extracted_country'].nunique()}")
    
    print(f"\n🏙️ EXTRACTED CITY:")
    print(f"   • Dolu kayıt: {city_filled:,} / {len(df):,} (%{city_pct:.1f})")
    print(f"   • Boş kayıt: {len(df) - city_filled:,} (%{100-city_pct:.1f})")
    print(f"   • Benzersiz şehir: {df['extracted_city'].nunique()}")
    
    # Top değerler
    print(f"\n🏆 TOP 10 ÜLKELER:")
    print("-"*40)
    top_countries = df['extracted_country'].value_counts().head(10)
    for i, (country, count) in enumerate(top_countries.items(), 1):
        pct = (count / country_filled) * 100
        print(f"   {i:2d}. {country} ({count:,} kayıt, %{pct:.1f})")
    
    print(f"\n🏆 TOP 10 ŞEHİRLER:")
    print("-"*40)
    top_cities = df['extracted_city'].value_counts().head(10)
    for i, (city, count) in enumerate(top_cities.items(), 1):
        pct = (count / city_filled) * 100
        print(f"   {i:2d}. {city} ({count:,} kayıt, %{pct:.1f})")
    
    # Çapraz tablo
    print(f"\n🔗 ÜLKE-ŞEHİR ÇAPRAZ TABLOSU (Top 5x5):")
    print("-"*50)
    if country_filled > 0 and city_filled > 0:
        crosstab = pd.crosstab(
            df['extracted_country'].fillna('Unknown'), 
            df['extracted_city'].fillna('Unknown')
        )
        # En büyük 5x5 göster
        top_countries_for_cross = df['extracted_country'].value_counts().head(5).index
        top_cities_for_cross = df['extracted_city'].value_counts().head(5).index
        
        subset = crosstab.loc[top_countries_for_cross, top_cities_for_cross]
        print(subset.to_string())
    
    # Kalite kontrolü
    print(f"\n🔍 KALİTE KONTROLÜ:")
    print("-"*40)
    
    # Suspicious patterns
    suspicious_countries = df[df['extracted_country'].str.len() < 3]['extracted_country'].value_counts()
    suspicious_cities = df[df['extracted_city'].str.len() < 3]['extracted_city'].value_counts()
    
    if len(suspicious_countries) > 0:
        print(f"   ⚠️  Şüpheli ülkeler (3 karakter altı): {len(suspicious_countries)}")
    if len(suspicious_cities) > 0:
        print(f"   ⚠️  Şüpheli şehirler (3 karakter altı): {len(suspicious_cities)}")
    
    # Consistency check
    turkey_rows = df[df['extracted_country'] == 'Turkey']
    if len(turkey_rows) > 0:
        turkish_cities_extracted = turkey_rows['extracted_city'].value_counts()
        print(f"   ✅ Türkiye'deki şehirler: {len(turkish_cities_extracted)} farklı şehir")
    
    # Dataset'i kaydet
    print(f"\n💾 DATASET KAYDETME:")
    print("-"*40)
    
    output_filename = 'linkedin_jobs_dataset_with_country_city.csv'
    df.to_csv(output_filename, index=False)
    
    print(f"✅ Kaydedildi: {output_filename}")
    print(f"✅ Boyut: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    print(f"✅ Yeni sütunlar: extracted_country, extracted_city")
    
    # Özet
    print(f"\n🎯 EXTRACTION ÖZET:")
    print("="*50)
    print(f"✅ Strategy 1 (formattedLocation): {strategy1_country:,} ülke, {strategy1_city:,} şehir")
    print(f"✅ Strategy 2 (Company Address): {strategy2_country:,} ülke, {strategy2_city:,} şehir") 
    print(f"✅ Strategy 3 (Pattern Matching): {strategy3_country:,} ülke, {strategy3_city:,} şehir")
    print(f"📊 TOPLAM BAŞARI ORANI:")
    print(f"   • Ülke: %{country_pct:.1f}")
    print(f"   • Şehir: %{city_pct:.1f}")
    
    return df

def additional_strategies():
    """Ek strateji önerileri"""
    print(f"\n💡 EK STRATEJİ ÖNERİLERİM:")
    print("="*80)
    
    print(f"🔄 DUPLICATE CLEANUP STRATEJİSİ:")
    print(f"   1. salary/location = formattedLocation → Sil")
    print(f"   2. merged_locationName ≈ formattedLocation → Sil") 
    print(f"   3. workplaceTypes/0 = jobWorkplaceTypes/0/localizedName → Sil")
    print(f"   💾 Tasarruf: 3 sütun, ~{(13591*3*8)/1024/1024:.1f} MB")
    
    print(f"\n🌍 GEOCODING STRATEJİSİ:")
    print(f"   1. extracted_city + extracted_country → Koordinat al")
    print(f"   2. Postal code'ları koordinatlara çevir")
    print(f"   3. Harita analizi için latitude/longitude sütunları")
    
    print(f"\n📊 LOCATION ANALYTICS STRATEJİSİ:")
    print(f"   1. Job density by city/country")
    print(f"   2. Remote vs On-site by location")
    print(f"   3. Salary analysis by geographic region")
    print(f"   4. Company size vs location analysis")
    
    print(f"\n🔧 DATA QUALITY STRATEJİSİ:")
    print(f"   1. Address standardization")
    print(f"   2. City name normalization (İstanbul vs Istanbul)")
    print(f"   3. Country code standardization")
    print(f"   4. Missing location imputation")
    
    print(f"\n🎯 NEXT STEPS OPTIONS:")
    print("-"*50)
    print(f"A) Sadece extraction yap, duplicateları tut")
    print(f"B) Extraction + duplicate cleanup")
    print(f"C) Full location analytics paketi")
    print(f"D) Geocoding ile koordinat ekleme")

if __name__ == "__main__":
    df_result = extract_country_city_smart()
    additional_strategies() 