import pandas as pd
import numpy as np
import re
from collections import Counter

def analyze_location_column(df, col_name):
    """Detaylı sütun analizi"""
    print(f"\n🔍 SÜTUN: {col_name}")
    print("="*80)
    
    # Temel istatistikler
    total_rows = len(df)
    null_count = df[col_name].isnull().sum()
    filled_count = total_rows - null_count
    null_pct = (null_count / total_rows) * 100
    unique_count = df[col_name].nunique()
    
    print(f"📊 İSTATİSTİKLER:")
    print(f"   • Toplam kayıt: {total_rows:,}")
    print(f"   • Dolu kayıt: {filled_count:,} ({100-null_pct:.1f}%)")
    print(f"   • Boş kayıt: {null_count:,} ({null_pct:.1f}%)")
    print(f"   • Benzersiz değer: {unique_count:,}")
    
    if filled_count == 0:
        print("❌ TAMAMEN BOŞ SÜTUN - SİLİNEBİLİR")
        return {
            'column': col_name,
            'recommendation': 'DELETE_EMPTY',
            'null_pct': null_pct,
            'unique_count': 0,
            'samples': [],
            'patterns': {},
            'extractable_info': []
        }
    
    # Veri örnekleri
    print(f"\n📝 VERİ ÖRNEKLERİ (İlk 15):")
    samples = df[col_name].dropna().unique()[:15]
    for i, sample in enumerate(samples, 1):
        sample_str = str(sample)
        if len(sample_str) > 80:
            sample_str = sample_str[:77] + "..."
        print(f"   {i:2d}. {sample_str}")
    
    # Değer dağılımı
    print(f"\n📈 EN YAYGIN DEĞERLER (İlk 10):")
    value_counts = df[col_name].value_counts().head(10)
    for i, (value, count) in enumerate(value_counts.items(), 1):
        pct = (count / filled_count) * 100
        value_str = str(value)
        if len(value_str) > 50:
            value_str = value_str[:47] + "..."
        print(f"   {i:2d}. {value_str} ({count:,} kayıt, %{pct:.1f})")
    
    # Pattern analizi
    patterns = analyze_patterns(df[col_name].dropna())
    print(f"\n🔍 PATTERN ANALİZİ:")
    for pattern, info in patterns.items():
        print(f"   • {pattern}: {info['count']:,} ({info['percentage']:.1f}%)")
        if info.get('examples'):
            print(f"     Örnek: {', '.join(info['examples'][:3])}")
    
    # Çıkarılabilir bilgiler
    extractable = analyze_extractable_info(df[col_name].dropna(), col_name)
    print(f"\n💎 ÇIKARILABİLİR BİLGİLER:")
    if extractable:
        for info_type, details in extractable.items():
            print(f"   • {info_type}: {details['description']}")
            if details.get('examples'):
                print(f"     Örnekler: {', '.join(details['examples'][:3])}")
    else:
        print("   ❌ Çıkarılabilir önemli bilgi yok")
    
    # Öneri
    recommendation = get_recommendation(null_pct, unique_count, patterns, extractable, filled_count)
    print(f"\n💡 ÖNERİ: {recommendation['action']}")
    print(f"   Açıklama: {recommendation['reason']}")
    
    return {
        'column': col_name,
        'recommendation': recommendation['action'],
        'null_pct': null_pct,
        'unique_count': unique_count,
        'filled_count': filled_count,
        'samples': list(samples),
        'patterns': patterns,
        'extractable_info': extractable,
        'reason': recommendation['reason']
    }

def analyze_patterns(series):
    """Veri pattern'lerini analiz et"""
    patterns = {}
    total = len(series)
    
    # Koordinat pattern'i (lat, lng)
    coord_count = 0
    # URL pattern'i
    url_count = 0
    # Kod pattern'i (sayı/harf kombinasyonları)
    code_count = 0
    # Metin pattern'i
    text_count = 0
    # Boş string
    empty_count = 0
    # JSON pattern'i
    json_count = 0
    
    coord_examples = []
    url_examples = []
    code_examples = []
    text_examples = []
    json_examples = []
    
    for value in series:
        value_str = str(value).strip()
        
        if not value_str:
            empty_count += 1
        elif re.match(r'^-?\d+\.\d+$', value_str) or re.match(r'^-?\d+\.\d+,-?\d+\.\d+$', value_str):
            coord_count += 1
            if len(coord_examples) < 3:
                coord_examples.append(value_str)
        elif value_str.startswith('http') or 'www.' in value_str:
            url_count += 1
            if len(url_examples) < 3:
                url_examples.append(value_str)
        elif value_str.startswith('{') or value_str.startswith('['):
            json_count += 1
            if len(json_examples) < 3:
                json_examples.append(value_str[:50])
        elif re.match(r'^[A-Z0-9\-_]+$', value_str) or re.match(r'^\d+$', value_str):
            code_count += 1
            if len(code_examples) < 3:
                code_examples.append(value_str)
        else:
            text_count += 1
            if len(text_examples) < 3:
                text_examples.append(value_str)
    
    if coord_count > 0:
        patterns['Koordinat'] = {
            'count': coord_count, 
            'percentage': (coord_count/total)*100,
            'examples': coord_examples
        }
    if url_count > 0:
        patterns['URL'] = {
            'count': url_count, 
            'percentage': (url_count/total)*100,
            'examples': url_examples
        }
    if json_count > 0:
        patterns['JSON'] = {
            'count': json_count, 
            'percentage': (json_count/total)*100,
            'examples': json_examples
        }
    if code_count > 0:
        patterns['Kod/ID'] = {
            'count': code_count, 
            'percentage': (code_count/total)*100,
            'examples': code_examples
        }
    if text_count > 0:
        patterns['Metin'] = {
            'count': text_count, 
            'percentage': (text_count/total)*100,
            'examples': text_examples
        }
    if empty_count > 0:
        patterns['Boş'] = {
            'count': empty_count, 
            'percentage': (empty_count/total)*100,
            'examples': ['']
        }
    
    return patterns

def analyze_extractable_info(series, col_name):
    """Çıkarılabilir önemli bilgileri analiz et"""
    extractable = {}
    
    samples = series.sample(min(1000, len(series))).tolist()
    
    # Ülke bilgisi
    countries = set()
    cities = set()
    coords = []
    
    turkish_cities = ['istanbul', 'ankara', 'izmir', 'bursa', 'antalya', 'adana', 'konya', 'gaziantep', 'kayseri', 'mersin']
    world_countries = ['turkey', 'germany', 'usa', 'uk', 'france', 'netherlands', 'canada', 'australia']
    
    for value in samples:
        value_str = str(value).lower()
        
        # Ülke tespiti
        for country in world_countries:
            if country in value_str:
                countries.add(country.title())
        
        # Şehir tespiti
        for city in turkish_cities:
            if city in value_str:
                cities.add(city.title())
        
        # Koordinat tespiti
        if re.search(r'-?\d+\.\d+', value_str):
            coord_match = re.findall(r'-?\d+\.\d+', value_str)
            if len(coord_match) >= 2:
                coords.append(f"{coord_match[0]}, {coord_match[1]}")
    
    if countries:
        extractable['Ülke Bilgisi'] = {
            'description': f'{len(countries)} farklı ülke tespit edildi',
            'examples': list(countries)[:5]
        }
    
    if cities:
        extractable['Şehir Bilgisi'] = {
            'description': f'{len(cities)} farklı şehir tespit edildi',
            'examples': list(cities)[:5]
        }
    
    if coords:
        extractable['Koordinat Bilgisi'] = {
            'description': f'{len(coords)} koordinat çifti tespit edildi',
            'examples': coords[:3]
        }
    
    # Postal kod tespiti
    postal_codes = []
    for value in samples:
        value_str = str(value)
        postal_matches = re.findall(r'\b\d{5}\b|\b\d{5}-\d{4}\b', value_str)
        postal_codes.extend(postal_matches)
    
    if postal_codes:
        extractable['Posta Kodu'] = {
            'description': f'{len(set(postal_codes))} farklı posta kodu tespit edildi',
            'examples': list(set(postal_codes))[:5]
        }
    
    return extractable

def get_recommendation(null_pct, unique_count, patterns, extractable, filled_count):
    """Sütun için öneri üret"""
    
    if null_pct > 95:
        return {
            'action': 'SİL (Çok Boş)',
            'reason': f'%{null_pct:.1f} boş, çok az veri var'
        }
    
    if extractable:
        return {
            'action': 'KORU (Değerli)',
            'reason': f'Çıkarılabilir bilgi var: {", ".join(extractable.keys())}'
        }
    
    if null_pct > 90:
        return {
            'action': 'SİLMEYİ DÜŞÜN',
            'reason': f'%{null_pct:.1f} boş ama kontrol et'
        }
    
    if unique_count < 10 and filled_count > 100:
        return {
            'action': 'KORU (Kategorik)',
            'reason': f'Az kategorili ({unique_count}) ama yararlı olabilir'
        }
    
    if 'Koordinat' in patterns:
        return {
            'action': 'KORU (Koordinat)',
            'reason': 'Harita/lokasyon analizi için değerli'
        }
    
    if unique_count > filled_count * 0.8:
        return {
            'action': 'DEĞERLENDİR',
            'reason': f'Çok benzersiz değer (%{unique_count/filled_count*100:.1f}), ID gibi'
        }
    
    return {
        'action': 'KORU',
        'reason': 'Standart veri, değerlendirme gerekli'
    }

def main():
    print("🌍 TÜM LOCATION SÜTUNLARI DETAYLI ANALİZ")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # Location sütunlarını bul
    location_keywords = ['location', 'address', 'city', 'country', 'region', 'locality', 'postal', 'place', 'geo', 'coord', 'lat', 'lng', 'fips']
    
    location_columns = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in location_keywords):
            location_columns.append(col)
    
    print(f"\n🗺️ Bulunan location sütunları: {len(location_columns)}")
    for i, col in enumerate(location_columns, 1):
        print(f"   {i:2d}. {col}")
    
    # Her sütunu detaylı analiz et
    analysis_results = []
    
    for col in location_columns:
        result = analyze_location_column(df, col)
        analysis_results.append(result)
    
    # Özet rapor
    print(f"\n\n📋 ÖZET RAPOR - TÜM LOCATION SÜTUNLARI")
    print("="*80)
    
    keep_columns = []
    delete_columns = []
    evaluate_columns = []
    
    for result in analysis_results:
        col_name = result['column']
        recommendation = result['recommendation']
        null_pct = result['null_pct']
        extractable = result['extractable_info']
        
        if 'SİL' in recommendation:
            delete_columns.append((col_name, null_pct, recommendation))
        elif 'KORU' in recommendation:
            keep_columns.append((col_name, null_pct, extractable, recommendation))
        else:
            evaluate_columns.append((col_name, null_pct, extractable, recommendation))
    
    print(f"\n✅ KORUNMASI GEREKEN SÜTUNLAR ({len(keep_columns)}):")
    print("-"*60)
    for col, null_pct, extractable, rec in keep_columns:
        print(f"• {col}")
        print(f"  └─ %{null_pct:.1f} boş, Çıkarılabilir: {', '.join(extractable.keys()) if extractable else 'Yok'}")
        print(f"  └─ Öneri: {rec}")
    
    print(f"\n❌ SİLİNEBİLİR SÜTUNLAR ({len(delete_columns)}):")
    print("-"*60)
    for col, null_pct, rec in delete_columns:
        print(f"• {col} (%{null_pct:.1f} boş) - {rec}")
    
    print(f"\n🤔 DEĞERLENDİRİLMESİ GEREKEN SÜTUNLAR ({len(evaluate_columns)}):")
    print("-"*60)
    for col, null_pct, extractable, rec in evaluate_columns:
        print(f"• {col}")
        print(f"  └─ %{null_pct:.1f} boş, Çıkarılabilir: {', '.join(extractable.keys()) if extractable else 'Yok'}")
        print(f"  └─ Öneri: {rec}")
    
    # Strateji önerisi
    print(f"\n🎯 STRATEJİ ÖNERİSİ:")
    print("-"*60)
    print(f"1. 🗑️  {len(delete_columns)} sütunu silebiliriz (çok boş)")
    print(f"2. ✅ {len(keep_columns)} sütunu kesinlikle korumalıyız")
    print(f"3. 🤔 {len(evaluate_columns)} sütunu için karar vermeliyiz")
    
    valuable_info = []
    for result in analysis_results:
        if result['extractable_info']:
            valuable_info.append({
                'column': result['column'],
                'info': result['extractable_info']
            })
    
    if valuable_info:
        print(f"\n💎 DEĞERLI BİLGİ KAYNAKLARI:")
        print("-"*60)
        for item in valuable_info:
            print(f"• {item['column']}:")
            for info_type, details in item['info'].items():
                print(f"  └─ {info_type}: {details['description']}")
    
    print(f"\n💭 SONRAKI ADIMLAR:")
    print("-"*60)
    print("1. Silinecek sütunları onaylayın")
    print("2. Değerli bilgileri çıkarmak için extraction scripti yazalım")
    print("3. Temizlenmiş location dataset'i oluşturalım")
    
    return analysis_results

if __name__ == "__main__":
    results = main() 