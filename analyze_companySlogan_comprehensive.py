import pandas as pd
import numpy as np
import re
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

def analyze_companySlogan_comprehensive():
    """company/companySlogan sütunu için 8 aşamalı kapsamlı analiz"""
    
    print("🔍 COMPANY/COMPANYSLOGAN COMPREHENSIVE ANALYSIS")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]} sütun")
    
    col_name = 'company/companySlogan'
    
    # Sütun var mı kontrol et
    if col_name not in df.columns:
        print(f"❌ '{col_name}' sütunu bulunamadı!")
        print(f"📋 Mevcut company sütunları:")
        company_cols = [col for col in df.columns if 'company' in col.lower()]
        for i, col in enumerate(company_cols, 1):
            print(f"   {i}. {col}")
        return None
    
    print(f"🎯 Analiz edilen sütun: {col_name}")
    print("="*80)
    
    # 1. SÜTUNUN NEYİ TEMSİL ETTİĞİ
    print(f"\n📊 1. SÜTUN REPREZENTASYONu")
    print("-"*60)
    
    print(f"🎯 SÜTUN TANIMI:")
    print(f"   • Sütun Adı: {col_name}")
    print(f"   • İş Bağlamı: Şirket sloganları/mottoları")
    print(f"   • Veri Tipi: {df[col_name].dtype}")
    print(f"   • Amaç: Şirket markasını ve değerlerini özetleyen kısa ifadeler")
    print(f"   • Kullanım Alanı: Marka tanıma, şirket kültürü analizi, pazarlama insights")
    
    # İlk 10 örnek göster
    print(f"\n📋 ÖRNEK VERİLER (İlk 10):")
    sample_data = df[col_name].dropna().head(10)
    for i, slogan in enumerate(sample_data, 1):
        slogan_preview = str(slogan)[:80] + "..." if len(str(slogan)) > 80 else str(slogan)
        print(f"   {i}. {slogan_preview}")
    
    # 2. VERİ TUTARLILIK KONTROLÜ
    print(f"\n🔍 2. VERİ TUTARLILIK KONTROLÜ")
    print("-"*60)
    
    total_rows = len(df)
    null_count = df[col_name].isna().sum()
    not_null_count = df[col_name].notna().sum()
    unique_count = df[col_name].nunique()
    
    print(f"📊 TEMEL İSTATİSTİKLER:")
    print(f"   • Toplam kayıt: {total_rows:,}")
    print(f"   • Dolu kayıt: {not_null_count:,} (%{(not_null_count/total_rows)*100:.1f})")
    print(f"   • Boş kayıt: {null_count:,} (%{(null_count/total_rows)*100:.1f})")
    print(f"   • Benzersiz değer: {unique_count:,}")
    print(f"   • Tekrar oranı: %{((not_null_count - unique_count)/not_null_count)*100:.1f}")
    
    # Diğer company sütunları ile tutarlılık kontrolü
    print(f"\n🔗 DİĞER COMPANY SÜTUNLARI İLE TUTARLILIK:")
    company_columns = [col for col in df.columns if 'company' in col.lower()]
    
    for other_col in company_columns[:5]:  # İlk 5 company sütunu
        if other_col != col_name:
            # Aynı şirket için farklı slogan var mı kontrol et
            company_slogan_check = df.groupby(other_col)[col_name].nunique()
            inconsistent_companies = company_slogan_check[company_slogan_check > 1]
            
            if len(inconsistent_companies) > 0:
                print(f"   ⚠️ {other_col} ile tutarsızlık:")
                print(f"     • {len(inconsistent_companies)} şirket için multiple slogan")
                print(f"     • Örnek: {inconsistent_companies.head(3).to_dict()}")
            else:
                print(f"   ✅ {other_col} ile tutarlı")
    
    # 3. VERİ TİPİ UYUMLULUĞU
    print(f"\n💻 3. VERİ TİPİ UYUMLULUK KONTROLÜ")
    print("-"*60)
    
    current_dtype = df[col_name].dtype
    print(f"🔍 MEVCUT VERİ TİPİ: {current_dtype}")
    
    # İçerik analizi
    non_string_count = 0
    numeric_count = 0
    special_char_count = 0
    
    for value in df[col_name].dropna():
        if not isinstance(value, str):
            non_string_count += 1
        
        str_value = str(value)
        if str_value.isdigit():
            numeric_count += 1
        
        if len(re.findall(r'[^a-zA-Z0-9\s.,!?-]', str_value)) > 0:
            special_char_count += 1
    
    print(f"📊 İÇERİK ANALİZİ:")
    print(f"   • String olmayan: {non_string_count}")
    print(f"   • Sadece numeric: {numeric_count}")
    print(f"   • Özel karakter içeren: {special_char_count}")
    
    # Önerilen veri tipi
    if current_dtype == 'object':
        print(f"   ✅ Mevcut 'object' tipi uygun (string veriler için)")
    else:
        print(f"   ⚠️ Önerilen tip: 'object' (string) - mevcut: {current_dtype}")
    
    # 4. BOŞ ALAN YOĞUNLUĞU ANALİZİ
    print(f"\n📉 4. BOŞ ALAN YOĞUNLUĞU VE DOLDURMA STRATEJİSİ")
    print("-"*60)
    
    null_percentage = (null_count / total_rows) * 100
    print(f"🔍 BOŞ VERİ ANALİZİ:")
    print(f"   • Boş kayıt sayısı: {null_count:,}")
    print(f"   • Boş kayıt oranı: %{null_percentage:.1f}")
    
    if null_percentage > 50:
        severity = "🔴 KRİTİK"
    elif null_percentage > 30:
        severity = "🟡 YÜKSEK"
    elif null_percentage > 10:
        severity = "🟠 ORTA"
    else:
        severity = "🟢 DÜŞÜK"
    
    print(f"   • Risk seviyesi: {severity}")
    
    # Doldurma stratejileri
    print(f"\n💡 DOLDURMA STRATEJİ ÖNERİLERİ:")
    print(f"   1. 📊 En sık kullanılan slogan ile doldur")
    print(f"   2. 🏢 Aynı şirket/sektördeki diğer sloganları kullan")
    print(f"   3. 🎯 'No slogan available' gibi standart değer")
    print(f"   4. 🤖 Company name'den otomatik slogan üret")
    print(f"   5. 🗑️ Boş kayıtları sil (veri kaybı riski)")
    
    # En sık kullanılan sloganlar
    top_slogans = df[col_name].value_counts().head(5)
    print(f"\n🏆 EN SIK KULLANILAN SLOGANLAR:")
    for i, (slogan, count) in enumerate(top_slogans.items(), 1):
        slogan_short = str(slogan)[:50] + "..." if len(str(slogan)) > 50 else str(slogan)
        print(f"   {i}. '{slogan_short}' - {count} kez")
    
    # 5. FORMAT STANDARDIZASYONU
    print(f"\n📝 5. FORMAT STANDARDIZASYON ANALİZİ")
    print("-"*60)
    
    format_issues = {
        'case_inconsistency': 0,
        'turkish_char_issues': 0,
        'extra_spaces': 0,
        'punctuation_issues': 0,
        'encoding_issues': 0
    }
    
    format_examples = {
        'case_inconsistency': [],
        'turkish_char_issues': [],
        'extra_spaces': [],
        'punctuation_issues': [],
        'encoding_issues': []
    }
    
    for value in df[col_name].dropna():
        str_value = str(value)
        
        # Case inconsistency check
        if str_value != str_value.lower() and str_value != str_value.upper() and str_value != str_value.title():
            format_issues['case_inconsistency'] += 1
            if len(format_examples['case_inconsistency']) < 3:
                format_examples['case_inconsistency'].append(str_value[:50])
        
        # Turkish character issues (ı vs i, ğ vs g etc.)
        turkish_chars = ['ı', 'ğ', 'ü', 'ş', 'ö', 'ç', 'İ', 'Ğ', 'Ü', 'Ş', 'Ö', 'Ç']
        if any(char in str_value for char in turkish_chars):
            # Check for mixed usage
            if ('i' in str_value and 'ı' in str_value) or ('I' in str_value and 'İ' in str_value):
                format_issues['turkish_char_issues'] += 1
                if len(format_examples['turkish_char_issues']) < 3:
                    format_examples['turkish_char_issues'].append(str_value[:50])
        
        # Extra spaces
        if '  ' in str_value or str_value.startswith(' ') or str_value.endswith(' '):
            format_issues['extra_spaces'] += 1
            if len(format_examples['extra_spaces']) < 3:
                format_examples['extra_spaces'].append(repr(str_value[:50]))
        
        # Punctuation issues
        if str_value.count('.') > 3 or str_value.count('!') > 2:
            format_issues['punctuation_issues'] += 1
            if len(format_examples['punctuation_issues']) < 3:
                format_examples['punctuation_issues'].append(str_value[:50])
    
    print(f"🔍 FORMAT SORUNLARI:")
    for issue_type, count in format_issues.items():
        if count > 0:
            status = "⚠️" if count > not_null_count * 0.1 else "💡"
            print(f"   {status} {issue_type.replace('_', ' ').title()}: {count} kayıt")
            if format_examples[issue_type]:
                print(f"     Örnekler: {format_examples[issue_type]}")
    
    # 6. ÇOĞULLAŞMIŞ SÜTUN ANALİZİ
    print(f"\n📊 6. ÇOĞULLAŞMIŞ SÜTUN KONTROL ANALİZİ")
    print("-"*60)
    
    # Benzer company sütunları ara
    related_columns = []
    for col in df.columns:
        if ('company' in col.lower() and 'slogan' in col.lower()) or \
           ('motto' in col.lower()) or ('tagline' in col.lower()):
            related_columns.append(col)
    
    print(f"🔍 İLGİLİ SÜTUNLAR:")
    if len(related_columns) <= 1:
        print(f"   ✅ Tek slogan sütunu bulundu: {col_name}")
        print(f"   ℹ️ Çoğullaşma sorunu yok")
    else:
        print(f"   ⚠️ Çoklu slogan sütunu tespit edildi:")
        for i, col in enumerate(related_columns, 1):
            col_count = df[col].notna().sum()
            print(f"     {i}. {col} - {col_count:,} dolu kayıt")
        
        print(f"\n💡 ÇOĞULLAŞMA ÇÖZÜMLERİ:")
        print(f"   1. 🔗 Sütunları birleştir (coalesce)")
        print(f"   2. 🎯 En dolu olan sütunu seç")
        print(f"   3. 📊 Öncelik sırasına göre merge et")
    
    # 7. DİĞER SÜTUNLAR İLE BENZERLİK KONTROLÜ
    print(f"\n🔗 7. DİĞER SÜTUNLAR İLE BENZERLİK ANALİZİ")
    print("-"*60)
    
    # Potansiyel benzer sütunları tespit et
    potential_similar = []
    for col in df.columns:
        if col != col_name and col not in related_columns:
            # String sütunları kontrol et
            if df[col].dtype == 'object':
                # Sample karşılaştırması
                sample_main = set(df[col_name].dropna().astype(str).str[:20].head(100))
                sample_other = set(df[col].dropna().astype(str).str[:20].head(100))
                
                if sample_main and sample_other:
                    similarity = len(sample_main & sample_other) / len(sample_main | sample_other)
                    if similarity > 0.3:  # %30+ benzerlik
                        potential_similar.append((col, similarity))
    
    print(f"🔍 BENZERLİK TARAMASI:")
    if not potential_similar:
        print(f"   ✅ Yüksek benzerlik gösteren sütun bulunamadı")
        print(f"   ℹ️ {col_name} benzersiz veri içeriyor")
    else:
        print(f"   ⚠️ Potansiyel benzer sütunlar:")
        for col, similarity in sorted(potential_similar, key=lambda x: x[1], reverse=True):
            print(f"     • {col}: %{similarity*100:.1f} benzerlik")
    
    # 8. ÖNERİLER VE SONUÇ
    print(f"\n💡 8. GENEL ÖNERİLER VE SONUÇ")
    print("-"*60)
    
    recommendations = []
    
    # Boş veri oranına göre öneri
    if null_percentage > 30:
        recommendations.append(f"🔴 KRİTİK: %{null_percentage:.1f} boş veri - doldurma stratejisi gerekli")
    elif null_percentage > 10:
        recommendations.append(f"🟡 ORTA: %{null_percentage:.1f} boş veri - opsiyonel doldurma")
    
    # Format sorunları için öneri
    total_format_issues = sum(format_issues.values())
    if total_format_issues > not_null_count * 0.1:
        recommendations.append(f"🔧 FORMAT: {total_format_issues} kayıt standardizasyon gerekiyor")
    
    # Çoğullaşma için öneri
    if len(related_columns) > 1:
        recommendations.append(f"🔗 ÇOĞULLAŞMA: {len(related_columns)} benzer sütun birleştirilebilir")
    
    # Veri tipi için öneri
    if current_dtype != 'object':
        recommendations.append(f"💻 TİP: 'object' tipine çevir")
    
    print(f"🎯 ÖNCELIK SIRASI:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")
    
    if not recommendations:
        print(f"   ✅ Sütun genel olarak iyi durumda!")
        print(f"   ℹ️ Küçük optimizasyonlar dışında major işlem gerekmiyor")
    
    # EKSTRA ÖNERİLER (Detected Issues)
    print(f"\n🚨 DETECTED ISSUES & EXTRA ÖNERİLER")
    print("-"*60)
    
    extra_recommendations = []
    
    # Slogan uzunluk analizi
    slogan_lengths = df[col_name].dropna().astype(str).str.len()
    avg_length = slogan_lengths.mean()
    max_length = slogan_lengths.max()
    min_length = slogan_lengths.min()
    
    print(f"📏 SLOGAN UZUNLUK ANALİZİ:")
    print(f"   • Ortalama: {avg_length:.1f} karakter")
    print(f"   • Maksimum: {max_length} karakter")
    print(f"   • Minimum: {min_length} karakter")
    
    if max_length > 200:
        extra_recommendations.append("📏 Çok uzun sloganlar var - description ile karışmış olabilir")
    
    if min_length < 3:
        extra_recommendations.append("📏 Çok kısa sloganlar var - veri kalitesi sorunu olabilir")
    
    # Dil analizi
    english_pattern = re.compile(r'^[a-zA-Z\s.,!?-]+$')
    turkish_pattern = re.compile(r'^[a-zA-ZıİğĞüÜşŞöÖçÇ\s.,!?-]+$')
    
    english_count = 0
    turkish_count = 0
    mixed_count = 0
    
    for value in df[col_name].dropna():
        str_value = str(value)
        if english_pattern.match(str_value):
            english_count += 1
        elif turkish_pattern.match(str_value):
            turkish_count += 1
        else:
            mixed_count += 1
    
    print(f"\n🌍 DİL DAĞILIMI:")
    print(f"   • İngilizce: {english_count}")
    print(f"   • Türkçe: {turkish_count}")
    print(f"   • Karışık/Diğer: {mixed_count}")
    
    if mixed_count > not_null_count * 0.1:
        extra_recommendations.append("🌍 Karışık dil kullanımı - standardizasyon gerekebilir")
    
    # Tekrar eden kelimeler
    all_words = []
    for value in df[col_name].dropna():
        words = str(value).lower().split()
        all_words.extend(words)
    
    word_freq = Counter(all_words)
    top_words = word_freq.most_common(10)
    
    print(f"\n🔤 EN SIK KULLANILAN KELİMELER:")
    for word, freq in top_words:
        print(f"   • '{word}': {freq} kez")
    
    if word_freq.most_common(1)[0][1] > not_null_count * 0.5:
        extra_recommendations.append("🔤 Aşırı tekrar eden kelimeler var - diversite eksikliği")
    
    print(f"\n🎯 EKSTRA ÖNERİLER:")
    for i, rec in enumerate(extra_recommendations, 1):
        print(f"   {i}. {rec}")
    
    return df

if __name__ == "__main__":
    result = analyze_companySlogan_comprehensive() 