import pandas as pd
import numpy as np

def analyze_workplace_columns_redundancy():
    """localizedName vs localizedDescription redundancy analizi"""
    
    print("🔍 WORKPLACE COLUMNS REDUNDANCY ANALİZİ")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_location_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    name_col = 'jobWorkplaceTypes/0/localizedName'
    desc_col = 'jobWorkplaceTypes/0/localizedDescription'
    
    print(f"\n📊 SÜTUN KARŞILAŞTIRMASI:")
    print(f"Name sütunu: {name_col}")
    print(f"Description sütunu: {desc_col}")
    print("-"*70)
    
    # Temel istatistikler
    print(f"📈 TEMEL İSTATİSTİKLER:")
    print(f"   • Name - Unique values: {df[name_col].nunique()}")
    print(f"   • Name - Null count: {df[name_col].isnull().sum()}")
    print(f"   • Description - Unique values: {df[desc_col].nunique()}")  
    print(f"   • Description - Null count: {df[desc_col].isnull().sum()}")
    
    # Değer dağılımları
    print(f"\n📊 NAME DAĞILIMI:")
    name_counts = df[name_col].value_counts()
    for value, count in name_counts.items():
        pct = (count / len(df) * 100)
        print(f"   • {value}: {count:,} (%{pct:.1f})")
    
    print(f"\n📊 DESCRIPTION DAĞILIMI:")
    desc_counts = df[desc_col].value_counts()
    for value, count in desc_counts.items():
        pct = (count / len(df) * 100)
        print(f"   • {value}: {count:,} (%{pct:.1f})")
    
    # Perfect mapping kontrolü
    print(f"\n🔗 MAPPING ANALİZİ:")
    print("-"*50)
    
    # Cross-tabulation
    crosstab = pd.crosstab(df[name_col].fillna('NULL'), 
                          df[desc_col].fillna('NULL'))
    print(f"CROSS-TABULATION:")
    print(crosstab)
    
    # 1:1 mapping kontrolü
    print(f"\n🎯 1:1 MAPPING KONTROLÜ:")
    mapping_dict = {}
    
    for idx, row in df.iterrows():
        name = row[name_col] if pd.notna(row[name_col]) else 'NULL'
        desc = row[desc_col] if pd.notna(row[desc_col]) else 'NULL'
        
        if name in mapping_dict:
            if mapping_dict[name] != desc:
                print(f"⚠️  INCONSISTENCY: {name} → multiple descriptions!")
                break
        else:
            mapping_dict[name] = desc
    
    print(f"DETECTED MAPPINGS:")
    for name, desc in mapping_dict.items():
        print(f"   • \"{name}\" → \"{desc}\"")
    
    # Perfect redundancy check
    is_perfect_redundancy = len(mapping_dict) == df[name_col].nunique()
    
    print(f"\n✅ REDUNDANCY SONUCU:")
    if is_perfect_redundancy:
        print(f"   🔴 PERFECT REDUNDANCY: Description sadece Name'in açıklaması!")
        print(f"   📝 Her name değeri için sadece 1 description var")
        print(f"   💾 Memory waste: İki sütun aynı bilgiyi farklı formatta tutuyor")
    else:
        print(f"   ✅ NO REDUNDANCY: Farklı bilgiler içeriyor")
    
    # Memory analysis
    print(f"\n💾 MEMORY ANALİZİ:")
    name_memory = df[name_col].memory_usage(deep=True) / 1024**2
    desc_memory = df[desc_col].memory_usage(deep=True) / 1024**2
    total_memory = name_memory + desc_memory
    
    print(f"   • Name memory: {name_memory:.2f} MB")
    print(f"   • Description memory: {desc_memory:.2f} MB")
    print(f"   • Total memory: {total_memory:.2f} MB")
    
    # Categorical optimization
    name_cat_memory = df[name_col].astype('category').memory_usage(deep=True) / 1024**2
    desc_cat_memory = df[desc_col].astype('category').memory_usage(deep=True) / 1024**2
    
    print(f"\n🔧 CATEGORICAL OPTIMIZATION:")
    print(f"   • Name as categorical: {name_cat_memory:.2f} MB")
    print(f"   • Description as categorical: {desc_cat_memory:.2f} MB")
    print(f"   • Total optimized: {name_cat_memory + desc_cat_memory:.2f} MB")
    print(f"   • Savings: {total_memory - (name_cat_memory + desc_cat_memory):.2f} MB")
    
    # Strategic recommendations
    print(f"\n💡 STRATEJİK ÖNERİLER:")
    print("="*50)
    
    if is_perfect_redundancy:
        print(f"🎯 REDUNDANCY DETECTED - SEÇENEKLER:")
        print(f"")
        print(f"OPTION 1: KEEP NAME ONLY")
        print(f"   ✅ Avantajlar:")
        print(f"   • Daha kısa ve öz (Remote, On-site, Hybrid)")
        print(f"   • Analytics için ideal")
        print(f"   • {desc_memory:.2f} MB memory tasarrufu")
        print(f"   ❌ Dezavantajlar:")
        print(f"   • Açıklama bilgisi kaybolur")
        print(f"   • User-friendly değil")
        print(f"")
        print(f"OPTION 2: KEEP DESCRIPTION ONLY")
        print(f"   ✅ Avantajlar:")
        print(f"   • Self-explanatory")
        print(f"   • Business user friendly")
        print(f"   • {name_memory:.2f} MB memory tasarrufu")
        print(f"   ❌ Dezavantajlar:")
        print(f"   • Uzun text - analytics için zor")
        print(f"   • Filtering/grouping zor")
        print(f"")
        print(f"OPTION 3: KEEP BOTH BUT OPTIMIZE")
        print(f"   ✅ Avantajlar:")
        print(f"   • Name: Analytics için")
        print(f"   • Description: Display için")
        print(f"   • Categorical conversion ile {total_memory - (name_cat_memory + desc_cat_memory):.2f} MB tasarrufu")
        print(f"   ❌ Dezavantajlar:")
        print(f"   • Still redundant")
        print(f"   • Maintenance overhead")
        print(f"")
        print(f"OPTION 4: CREATE HYBRID SOLUTION")
        print(f"   • Name'i primary key olarak kullan")
        print(f"   • Description'ı lookup table olarak tutma")
        print(f"   • İhtiyaç halinde join")
        
        # Final recommendation
        print(f"\n🏆 EN İYİ ÖNERİ:")
        print(f"   📊 ANALYTICS ODAKLI: OPTION 1 (Keep Name only)")
        print(f"   🎨 BUSINESS ODAKLI: OPTION 2 (Keep Description only)")
        print(f"   ⚖️  BALANCED: OPTION 3 (Keep both, optimize)")
        
    else:
        print(f"✅ İki sütun farklı bilgiler içeriyor - ikisini de tutmalıyız")
    
    return df, mapping_dict

if __name__ == "__main__":
    df, mappings = analyze_workplace_columns_redundancy() 