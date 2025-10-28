import pandas as pd
import numpy as np

def analyze_deletable_columns():
    """Silinebilir location sütunlarını analiz et"""
    
    print("🗑️ SİLİNEBİLİR LOCATION SÜTUNLARI ANALİZİ")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_with_country_city.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    print(f"✅ Yeni sütunlar mevcut: extracted_country, extracted_city")
    
    # Tüm location sütunları
    all_location_columns = [
        'company/companyAddress/addressCountry',
        'company/companyAddress/addressLocality', 
        'company/companyAddress/addressRegion',
        'company/companyAddress/postalCode',
        'company/companyAddress/streetAddress',
        'company/companyAddress/type',
        'country',
        'formattedLocation',
        'jobWorkplaceTypes/0/entityUrn',
        'jobWorkplaceTypes/0/localizedDescription', 
        'jobWorkplaceTypes/0/localizedName',
        'jobWorkplaceTypes/0/workplaceTypeEnum',
        'location/countryISOCode',
        'salary/location',
        'workplaceTypes/0',
        'merged_locationName',
        'merged_locationUrn',
        'company_desc_geographic_reach'
    ]
    
    print(f"\n📋 SÜTUN KATEGORİZASYONU:")
    print("="*80)
    
    # 1. KESINLIKLE SİLİNEBİLİR (Duplicate/Redundant)
    definitely_deletable = {
        'salary/location': 'formattedLocation ile %100 aynı',
        'merged_locationName': 'formattedLocation ile %99.9 aynı', 
        'workplaceTypes/0': 'jobWorkplaceTypes/0/localizedName ile aynı',
        'country': 'extracted_country ile replaceable',
        'location/countryISOCode': 'extracted_country ile replaceable',
        'jobWorkplaceTypes/0/entityUrn': 'ID field, workplace type için localizedName yeterli',
        'jobWorkplaceTypes/0/workplaceTypeEnum': 'localizedName ile aynı data, farklı format',
        'merged_locationUrn': 'ID field, artık extracted data var'
    }
    
    # 2. BÜYÜK İHTİMALLE SİLİNEBİLİR (Low value after extraction)
    probably_deletable = {
        'company/companyAddress/addressCountry': 'Artık extracted_country var (%88 null)',
        'company/companyAddress/addressLocality': 'Artık extracted_city var (%88 null)',
        'company/companyAddress/addressRegion': 'Bölge bilgisi, şehir yeterli (%92 null)',
        'company/companyAddress/postalCode': 'Posta kodu detayı gereksiz (%91 null)',
        'company/companyAddress/streetAddress': 'Adres detayı gereksiz (%91 null)',
        'company/companyAddress/type': 'Hep "PostalAddress", gereksiz (%88 null)'
    }
    
    # 3. TUTULMASI DÜŞÜNÜLEBILIR (Potential value)
    keep_candidates = {
        'formattedLocation': 'Orijinal data, reference olarak tutulabilir',
        'jobWorkplaceTypes/0/localizedName': 'Remote/On-site/Hybrid - workplace type (location değil)',
        'jobWorkplaceTypes/0/localizedDescription': 'Workplace type açıklaması',
        'company_desc_geographic_reach': 'Şirket erişimi: Global/Local/National/Regional'
    }
    
    print(f"🔴 KESINLIKLE SİLİNEBİLİR ({len(definitely_deletable)} sütun):")
    print("-"*60)
    total_definitely = 0
    for col, reason in definitely_deletable.items():
        if col in df.columns:
            memory_mb = df[col].memory_usage(deep=True) / 1024**2
            total_definitely += memory_mb
            print(f"• {col}")
            print(f"  └─ Neden: {reason}")
            print(f"  └─ Memory: {memory_mb:.2f} MB")
        else:
            print(f"• {col} (BULUNAMADI)")
    
    print(f"🟡 BÜYÜK İHTİMALLE SİLİNEBİLİR ({len(probably_deletable)} sütun):")
    print("-"*60)
    total_probably = 0
    for col, reason in probably_deletable.items():
        if col in df.columns:
            memory_mb = df[col].memory_usage(deep=True) / 1024**2
            total_probably += memory_mb
            null_pct = df[col].isnull().sum() / len(df) * 100
            print(f"• {col}")
            print(f"  └─ Neden: {reason}")
            print(f"  └─ Memory: {memory_mb:.2f} MB")
            print(f"  └─ Null: %{null_pct:.1f}")
        else:
            print(f"• {col} (BULUNAMADI)")
    
    print(f"🟢 TUTULMASI DÜŞÜNÜLEBİLİR ({len(keep_candidates)} sütun):")
    print("-"*60)
    total_keep = 0
    for col, reason in keep_candidates.items():
        if col in df.columns:
            memory_mb = df[col].memory_usage(deep=True) / 1024**2
            total_keep += memory_mb
            unique_count = df[col].nunique()
            print(f"• {col}")
            print(f"  └─ Neden: {reason}")
            print(f"  └─ Memory: {memory_mb:.2f} MB")
            print(f"  └─ Unique: {unique_count:,}")
        else:
            print(f"• {col} (BULUNAMADI)")
    
    # Özet
    print(f"\n📊 MEMORY TASARRUF POTANSİYELİ:")
    print("="*60)
    print(f"🔴 Kesinlikle silinebilir: {total_definitely:.2f} MB")
    print(f"🟡 Büyük ihtimalle silinebilir: {total_probably:.2f} MB")
    print(f"🟢 Tutulabilir: {total_keep:.2f} MB")
    print(f"💾 TOPLAM TASARRUF: {total_definitely + total_probably:.2f} MB")
    
    # Sütun sayısı tasarrufu
    total_deletable_count = len(definitely_deletable) + len(probably_deletable)
    print(f"📉 SÜTUN SAYISI TASARRUFU: {total_deletable_count} sütun")
    print(f"📊 KALAN SÜTUN SAYISI: {df.shape[1] - total_deletable_count} sütun")
    
    # Comparison analizi
    print(f"\n🔍 DUPLICATE VERIFICATION:")
    print("-"*60)
    
    # salary/location vs formattedLocation
    if 'salary/location' in df.columns and 'formattedLocation' in df.columns:
        same_count = (df['salary/location'] == df['formattedLocation']).sum()
        print(f"• salary/location = formattedLocation: {same_count:,}/{len(df):,} (%{same_count/len(df)*100:.1f})")
    
    # merged_locationName vs formattedLocation  
    if 'merged_locationName' in df.columns and 'formattedLocation' in df.columns:
        same_count = (df['merged_locationName'] == df['formattedLocation']).sum()
        print(f"• merged_locationName = formattedLocation: {same_count:,}/{len(df):,} (%{same_count/len(df)*100:.1f})")
    
    # workplaceTypes/0 vs jobWorkplaceTypes/0/localizedName
    if 'workplaceTypes/0' in df.columns and 'jobWorkplaceTypes/0/localizedName' in df.columns:
        same_count = (df['workplaceTypes/0'] == df['jobWorkplaceTypes/0/localizedName']).sum()
        print(f"• workplaceTypes/0 = jobWorkplaceTypes/0/localizedName: {same_count:,}/{len(df):,} (%{same_count/len(df)*100:.1f})")
    
    # Strateji önerileri
    print(f"\n🎯 STRATEJİ ÖNERİLERİ:")
    print("="*60)
    
    print(f"OPTION A - CONSERVATIVE (Güvenli):")
    print(f"  • Sadece %100 duplicate olanları sil ({len([c for c in definitely_deletable if 'duplicate' in definitely_deletable[c].lower() or 'aynı' in definitely_deletable[c]])}) sütun)")
    print(f"  • formattedLocation, workplace type ve geographic reach tutulsun")
    
    print(f"\nOPTION B - MODERATE (Dengeli):")
    print(f"  • Kesinlikle silinebilir ({len(definitely_deletable)}) + company address ({len([c for c in probably_deletable if 'company/' in c])}) sütunları sil")
    print(f"  • Ana location ve workplace bilgileri tutulsun")
    
    print(f"\nOPTION C - AGGRESSIVE (Maksimum tasarruf):")
    print(f"  • Tüm eski location sütunlarını sil ({total_deletable_count} sütun)")
    print(f"  • Sadece extracted_country, extracted_city, workplace type tut")
    
    print(f"\nOPTION D - CUSTOM:")
    print(f"  • Size özel kombinasyon")
    
    # Liste halinde return et
    return {
        'definitely_deletable': list(definitely_deletable.keys()),
        'probably_deletable': list(probably_deletable.keys()),
        'keep_candidates': list(keep_candidates.keys()),
        'memory_savings': {
            'definitely': total_definitely,
            'probably': total_probably,
            'keep': total_keep
        }
    }

if __name__ == "__main__":
    result = analyze_deletable_columns() 