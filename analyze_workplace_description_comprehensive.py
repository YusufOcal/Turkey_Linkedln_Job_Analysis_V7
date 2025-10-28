import pandas as pd
import numpy as np
import re
from collections import Counter

def analyze_workplace_description_comprehensive():
    """jobWorkplaceTypes/0/localizedDescription sütunu için 8-Phase kapsamlı analiz"""
    
    print("🏢 WORKPLACE DESCRIPTION SÜTUNU KAPSAMLI ANALİZ")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_location_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    col_name = 'jobWorkplaceTypes/0/localizedDescription'
    if col_name not in df.columns:
        print(f"❌ HATA: {col_name} sütunu bulunamadı!")
        return
    
    print(f"\n🔍 ANALİZ EDİLEN SÜTUN: {col_name}")
    print("="*80)
    
    # PHASE 1: SÜTUNUN TEMSİL ETTİĞİ ANLAM
    print(f"\n📖 PHASE 1: SÜTUNUN ANLAMI VE TEMSİLİ")
    print("-"*60)
    
    print(f"SÜTUN TANIMI:")
    print(f"• jobWorkplaceTypes/0/localizedDescription")
    print(f"• LinkedIn'in workplace type kategorilerinin açıklamalı versiyonu")
    print(f"• İş yerinde çalışma şeklinin detaylı açıklaması")
    print(f"• Remote/On-site/Hybrid modlarının employer perspektifinden tanımı")
    print(f"• Çalışanların iş yerinde nasıl çalışacağını belirten policy açıklaması")
    
    # PHASE 2: DATA CONSISTENCY & INTEGRITY CHECK
    print(f"\n🔍 PHASE 2: VERİ TUTARLILIĞI VE BÜTÜNLÜK KONTROLÜ")
    print("-"*60)
    
    # Temel istatistikler
    total_rows = len(df)
    null_count = df[col_name].isnull().sum()
    filled_count = total_rows - null_count
    null_pct = (null_count / total_rows) * 100
    unique_count = df[col_name].nunique()
    
    print(f"📊 TEMEL İSTATİSTİKLER:")
    print(f"   • Toplam kayıt: {total_rows:,}")
    print(f"   • Dolu kayıt: {filled_count:,} ({100-null_pct:.1f}%)")
    print(f"   • Boş kayıt: {null_count:,} ({null_pct:.1f}%)")
    print(f"   • Benzersiz değer: {unique_count:,}")
    print(f"   • Data type: {df[col_name].dtype}")
    
    # Değer dağılımı
    print(f"\n📈 DEĞER DAĞILIMI:")
    value_counts = df[col_name].value_counts()
    for i, (value, count) in enumerate(value_counts.items(), 1):
        pct = (count / filled_count) * 100 if filled_count > 0 else 0
        print(f"   {i:2d}. \"{value}\" ({count:,} kayıt, %{pct:.1f})")
    
    # Diğer workplace sütunları ile tutarlılık kontrolü
    print(f"\n🔗 DİĞER WORKPLACE SÜTUNLARI İLE KARŞILAŞTIRMA:")
    
    related_col = 'jobWorkplaceTypes/0/localizedName'
    if related_col in df.columns:
        print(f"\n{col_name} vs {related_col}:")
        crosstab = pd.crosstab(df[col_name].fillna('NULL'), 
                              df[related_col].fillna('NULL'), 
                              margins=True)
        print(crosstab)
        
        # Consistency check
        inconsistencies = []
        for idx, row in df.iterrows():
            desc = str(row[col_name]).lower() if pd.notna(row[col_name]) else ''
            name = str(row[related_col]).lower() if pd.notna(row[related_col]) else ''
            
            # Expected mappings
            if 'remote' in name and 'off-site' not in desc and desc != '':
                inconsistencies.append(f"Row {idx}: name='{name}' but desc='{desc}'")
            elif 'on-site' in name and 'in-person' not in desc and desc != '':
                inconsistencies.append(f"Row {idx}: name='{name}' but desc='{desc}'")
            elif 'hybrid' in name and 'on-site and off-site' not in desc and desc != '':
                inconsistencies.append(f"Row {idx}: name='{name}' but desc='{desc}'")
        
        if inconsistencies:
            print(f"\n⚠️  TUTARSIZLIK TESPİT EDİLDİ ({len(inconsistencies)} kayıt):")
            for i, inconsistency in enumerate(inconsistencies[:5]):  # İlk 5'i göster
                print(f"   {i+1}. {inconsistency}")
            if len(inconsistencies) > 5:
                print(f"   ... ve {len(inconsistencies)-5} tane daha")
        else:
            print(f"✅ TUTARLILIK: Tüm veriler consistent")
    
    # PHASE 3: DATA TYPE COMPATIBILITY
    print(f"\n🔧 PHASE 3: VERİ TİPİ UYUMLULUK KONTROLÜ")
    print("-"*60)
    
    current_dtype = df[col_name].dtype
    print(f"Mevcut veri tipi: {current_dtype}")
    
    # Sample values için type check
    sample_values = df[col_name].dropna().head(10)
    print(f"\nÖrnek değerler:")
    for i, value in enumerate(sample_values, 1):
        value_type = type(value).__name__
        value_str = str(value)
        print(f"   {i:2d}. {value_str} (type: {value_type})")
    
    # Type compatibility check
    print(f"\n🔍 TİP UYUMLULUK DEĞERLENDİRMESİ:")
    if current_dtype == 'object':
        print(f"✅ String/Object type uygun - workplace descriptions için ideal")
    else:
        print(f"⚠️  Object olmayan tip: {current_dtype}")
        print(f"   → String'e convert etmek gerekebilir")
    
    # PHASE 4: NULL DENSITY ANALYSIS
    print(f"\n🕳️ PHASE 4: BOŞ ALAN YOĞUNLUĞU ANALİZİ")
    print("-"*60)
    
    print(f"Null yoğunluğu: %{null_pct:.1f}")
    
    if null_pct > 0:
        print(f"\n💡 NULL DEĞERLERİ DOLDURMA STRATEJİLERİ:")
        
        # Strategy 1: localizedName'den türet
        if related_col in df.columns:
            print(f"1. STRATEGY: localizedName'den türetme")
            null_mask = df[col_name].isnull()
            null_with_name = df[null_mask & df[related_col].notna()]
            
            mapping_suggestions = {
                'Remote': 'Employees work off-site.',
                'On-site': 'Employees come to work in-person.',
                'Hybrid': 'Employees work on-site and off-site.'
            }
            
            for name, suggested_desc in mapping_suggestions.items():
                count = (null_with_name[related_col].str.contains(name, case=False, na=False)).sum()
                if count > 0:
                    print(f"   • {name} ({count:,} kayıt) → \"{suggested_desc}\"")
        
        print(f"\n2. STRATEGY: Forward/backward fill (sequential fill)")
        print(f"3. STRATEGY: Default value assignment")
        print(f"4. STRATEGY: Pattern-based inference")
        
    else:
        print(f"✅ NULL YOK: Tüm değerler dolu")
    
    # PHASE 5: DATA TYPE OPTIMIZATION
    print(f"\n⚡ PHASE 5: VERİ TİPİ OPTİMİZASYONU")
    print("-"*60)
    
    memory_current = df[col_name].memory_usage(deep=True) / 1024**2
    print(f"Mevcut memory kullanımı: {memory_current:.2f} MB")
    
    # Categorical optimization potential
    if unique_count <= 10:  # Low cardinality
        print(f"\n💾 CATEGORICAL CONVERSION ÖNERİSİ:")
        print(f"   • Benzersiz değer sayısı: {unique_count}")
        print(f"   • Categorical'a convert etmek memory tasarrufu sağlar")
        
        # Test categorical conversion
        test_categorical = df[col_name].astype('category')
        memory_categorical = test_categorical.memory_usage(deep=True) / 1024**2
        savings = memory_current - memory_categorical
        savings_pct = (savings / memory_current * 100) if memory_current > 0 else 0
        
        print(f"   • Categorical memory: {memory_categorical:.2f} MB")
        print(f"   • Tasarruf: {savings:.2f} MB (%{savings_pct:.1f})")
        
        if savings_pct > 10:
            print(f"   ✅ ÖNERİ: Categorical conversion yapılmalı")
        else:
            print(f"   ℹ️  ÖNERİ: Mevcut tip yeterli")
    else:
        print(f"   ℹ️  Yüksek cardinality ({unique_count}) - object type uygun")
    
    # PHASE 6: FORMAT STANDARDIZATION
    print(f"\n🔤 PHASE 6: FORMAT STANDARDIZASYONU")
    print("-"*60)
    
    # Case consistency check
    case_issues = []
    char_issues = []
    whitespace_issues = []
    
    for value in df[col_name].dropna().unique():
        value_str = str(value)
        
        # Case issues
        if value_str != value_str.strip():
            whitespace_issues.append(value_str)
        
        # Character encoding issues (Turkish chars)
        if any(char in value_str for char in ['ı', 'ğ', 'ü', 'ş', 'ö', 'ç']):
            char_issues.append(value_str)
            
        # Multiple spaces
        if '  ' in value_str:
            whitespace_issues.append(value_str)
    
    print(f"FORMAT KONTROLLERI:")
    print(f"   • Whitespace issues: {len(whitespace_issues)}")
    print(f"   • Turkish character issues: {len(char_issues)}")
    
    if whitespace_issues:
        print(f"\n🧹 WHITESPACE TEMİZLEME GEREKLİ:")
        for issue in whitespace_issues[:3]:
            print(f"   • \"{issue}\" → \"{issue.strip()}\"")
    
    if char_issues:
        print(f"\n🇹🇷 TÜRKÇE KARAKTER DURUMU:")
        for issue in char_issues[:3]:
            print(f"   • \"{issue}\"")
        print(f"   ℹ️  Bu workplace descriptions için normal olabilir")
    
    # PHASE 7: MULTIPLE PATTERN ANALYSIS
    print(f"\n🔍 PHASE 7: ÇOK DEĞİŞKENLİ PATTERN ANALİZİ")
    print("-"*60)
    
    patterns = {
        'sentence_structure': 0,
        'single_word': 0,
        'phrase': 0,
        'technical_term': 0
    }
    
    pattern_examples = {
        'sentence_structure': [],
        'single_word': [],
        'phrase': [],
        'technical_term': []
    }
    
    for value in df[col_name].dropna().unique():
        value_str = str(value).strip()
        
        if value_str.endswith('.') and len(value_str.split()) > 3:
            patterns['sentence_structure'] += 1
            if len(pattern_examples['sentence_structure']) < 3:
                pattern_examples['sentence_structure'].append(value_str)
        elif len(value_str.split()) == 1:
            patterns['single_word'] += 1
            if len(pattern_examples['single_word']) < 3:
                pattern_examples['single_word'].append(value_str)
        elif len(value_str.split()) <= 3:
            patterns['phrase'] += 1
            if len(pattern_examples['phrase']) < 3:
                pattern_examples['phrase'].append(value_str)
        else:
            patterns['technical_term'] += 1
            if len(pattern_examples['technical_term']) < 3:
                pattern_examples['technical_term'].append(value_str)
    
    print(f"PATTERN DAĞILIMI:")
    for pattern, count in patterns.items():
        print(f"   • {pattern}: {count} farklı değer")
        if pattern_examples[pattern]:
            print(f"     Örnekler: {', '.join(pattern_examples[pattern])}")
    
    # PHASE 8: COLUMN SIMILARITY ANALYSIS
    print(f"\n🔗 PHASE 8: SÜTUN BENZERLİK ANALİZİ")
    print("-"*60)
    
    # Related columns to compare
    similar_candidates = [
        'jobWorkplaceTypes/0/localizedName',
        'company_desc_geographic_reach',
    ]
    
    similarities = []
    
    for candidate in similar_candidates:
        if candidate in df.columns:
            print(f"\n{col_name} vs {candidate}:")
            
            # Value overlap check
            set1 = set(df[col_name].dropna().astype(str))
            set2 = set(df[candidate].dropna().astype(str))
            
            if len(set1) > 0 and len(set2) > 0:
                overlap = len(set1.intersection(set2))
                similarity = overlap / len(set1.union(set2))
                
                print(f"   • {col_name} unique values: {len(set1)}")
                print(f"   • {candidate} unique values: {len(set2)}")
                print(f"   • Overlap: {overlap}")
                print(f"   • Similarity: {similarity:.1%}")
                
                if similarity > 0.7:
                    similarities.append((candidate, similarity, "HIGH - Consider consolidation"))
                elif similarity > 0.3:
                    similarities.append((candidate, similarity, "MEDIUM - Review relationship"))
                else:
                    similarities.append((candidate, similarity, "LOW - Different information"))
            
            # Semantic relationship check (localizedName vs localizedDescription)
            if candidate == 'jobWorkplaceTypes/0/localizedName':
                print(f"\n🧠 SEMANTİK İLİŞKİ ANALİZİ:")
                relationship_check = pd.crosstab(df[candidate].fillna('NULL'), 
                                               df[col_name].fillna('NULL'))
                print(f"   • Bu iki sütun aynı workplace type'ı farklı formatlarda temsil ediyor")
                print(f"   • localizedName: Kısa etiket (Remote, On-site, Hybrid)")
                print(f"   • localizedDescription: Açıklamalı versiyon")
                print(f"   • İkisi de gerekli: Name = category, Description = explanation")
    
    # Final recommendations
    print(f"\n💡 SONUÇ VE ÖNERİLER")
    print("="*60)
    
    recommendations = []
    
    # Data quality recommendations
    if null_pct > 5:
        recommendations.append(f"🔧 NULL FIX: %{null_pct:.1f} null değeri localizedName'den türetilmeli")
    
    if whitespace_issues:
        recommendations.append(f"🧹 FORMAT FIX: {len(whitespace_issues)} değer whitespace temizliği gerekiyor")
    
    if unique_count <= 10 and memory_current > 0.1:
        recommendations.append(f"💾 OPTİMİZASYON: Categorical conversion ile memory tasarrufu")
    
    # Consistency recommendations
    if 'inconsistencies' in locals() and inconsistencies:
        recommendations.append(f"⚠️  TUTARLILIK: {len(inconsistencies)} tutarsızlık düzeltilmeli")
    
    # Column relationship recommendations
    for candidate, sim, rec in similarities:
        if "HIGH" in rec:
            recommendations.append(f"🔗 REDUNDANCY: {candidate} ile yüksek benzerlik - konsolidasyon düşünülmeli")
    
    if recommendations:
        print(f"ÖNERİLER:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
    else:
        print(f"✅ SÜTUN İYİ DURUMDA: Major issue tespit edilmedi")
    
    # Strategic recommendations
    print(f"\n🎯 STRATEJİK ÖNERİLER:")
    print(f"1. KEEP COLUMN: workplace type açıklaması business value taşıyor")
    print(f"2. QUALITY IMPROVEMENT: Format standardization ve null filling")
    print(f"3. RELATIONSHIP: localizedName ile perfect complement")
    print(f"4. ANALYTICS: Remote work analysis için valuable")
    
    return df

if __name__ == "__main__":
    result = analyze_workplace_description_comprehensive() 