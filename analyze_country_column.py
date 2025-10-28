import pandas as pd

def analyze_country_column():
    """country sütununu detaylı analiz et ve diğer sütunlarla karşılaştır"""
    
    print("🌍 COUNTRY SÜTUNU DETAYLI ANALİZ")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_location_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # country sütunu analizi
    print(f"\n📊 COUNTRY SÜTUNU ANALİZİ:")
    print("-"*60)
    
    if 'country' not in df.columns:
        print("❌ HATA: country sütunu bulunamadı!")
        return
    
    # Temel istatistikler
    total_rows = len(df)
    null_count = df['country'].isnull().sum()
    filled_count = total_rows - null_count
    null_pct = (null_count / total_rows) * 100
    unique_count = df['country'].nunique()
    
    print(f"• Toplam kayıt: {total_rows:,}")
    print(f"• Dolu kayıt: {filled_count:,} ({100-null_pct:.1f}%)")
    print(f"• Boş kayıt: {null_count:,} ({null_pct:.1f}%)")
    print(f"• Benzersiz değer: {unique_count:,}")
    print(f"• Data type: {df['country'].dtype}")
    
    # Değer dağılımı
    print(f"\n📈 COUNTRY SÜTUNU DEĞERLERİ:")
    print("-"*40)
    value_counts = df['country'].value_counts()
    for i, (value, count) in enumerate(value_counts.items(), 1):
        pct = (count / filled_count) * 100
        print(f"   {i:2d}. {value} ({count:,} kayıt, %{pct:.1f})")
    
    # Diğer country/location sütunlarıyla karşılaştırma
    print(f"\n🔍 DİĞER SÜTUNLARLA KARŞILAŞTIRMA:")
    print("="*60)
    
    # company/Country ile karşılaştır
    if 'company/Country' in df.columns:
        print(f"\n1️⃣ country vs company/Country:")
        print("-"*40)
        
        # Değer dağılımları
        country_values = df['country'].value_counts()
        company_country_values = df['company/Country'].value_counts()
        
        print(f"country unique values: {df['country'].nunique()}")
        print(f"company/Country unique values: {df['company/Country'].nunique()}")
        
        print(f"\ncountry değerleri:")
        for value, count in country_values.items():
            print(f"   • {value}: {count:,}")
        
        print(f"\ncompany/Country değerleri (top 10):")
        for i, (value, count) in enumerate(company_country_values.head(10).items(), 1):
            print(f"   {i:2d}. {value}: {count:,}")
        
        # Overlap analizi
        print(f"\n🔗 OVERLAP ANALİZİ:")
        print("-"*30)
        
        # Her kayıt için country vs company/Country
        comparison_df = df[['country', 'company/Country']].copy()
        
        # TR vs Turkey karşılaştırması
        tr_rows = df[df['country'] == 'TR']
        tr_company_countries = tr_rows['company/Country'].value_counts()
        print(f"country='TR' olanların company/Country değerleri:")
        for value, count in tr_company_countries.items():
            print(f"   • {value}: {count:,}")
        
        # OO nedir?
        oo_rows = df[df['country'] == 'OO']
        oo_company_countries = oo_rows['company/Country'].value_counts()
        print(f"\ncountry='OO' olanların company/Country değerleri:")
        for value, count in oo_company_countries.items():
            print(f"   • {value}: {count:,}")
    
    # formattedLocation ile karşılaştırma
    if 'formattedLocation' in df.columns:
        print(f"\n2️⃣ country vs formattedLocation:")
        print("-"*40)
        
        # TR olanların formattedLocation'ları
        tr_formatted = df[df['country'] == 'TR']['formattedLocation'].value_counts().head(10)
        print(f"country='TR' olanların top formattedLocation değerleri:")
        for i, (value, count) in enumerate(tr_formatted.items(), 1):
            print(f"   {i:2d}. {value}: {count:,}")
        
        # OO olanların formattedLocation'ları  
        oo_formatted = df[df['country'] == 'OO']['formattedLocation'].value_counts().head(10)
        print(f"\ncountry='OO' olanların top formattedLocation değerleri:")
        for i, (value, count) in enumerate(oo_formatted.items(), 1):
            print(f"   {i:2d}. {value}: {count:,}")
    
    # Mantıksal analiz
    print(f"\n🧠 MANTIKSAL ANALİZ:")
    print("="*50)
    
    # country sütununun anlamını çöz
    print(f"COUNTRY SÜTUNU ANLAMI:")
    print(f"• TR = Turkey (Türkiye iş ilanları)")
    print(f"• OO = Other/Overseas (Türkiye dışı iş ilanları)")
    print(f"• Bu sütun job location'ı değil, job target country'si gibi görünüyor")
    
    # Çapraz analiz
    print(f"\nÇAPRAZ ANALİZ:")
    crosstab = pd.crosstab(df['country'], df['company/Country'], margins=True)
    print(crosstab)
    
    # Sonuç ve öneri
    print(f"\n💡 SONUÇ VE ÖNERİ:")
    print("="*50)
    
    # Pattern'ları analiz et
    tr_turkey_match = 0
    oo_non_turkey_match = 0
    
    for idx, row in df.iterrows():
        if row['country'] == 'TR' and row['company/Country'] == 'Turkey':
            tr_turkey_match += 1
        elif row['country'] == 'OO' and row['company/Country'] != 'Turkey':
            oo_non_turkey_match += 1
    
    total_tr = (df['country'] == 'TR').sum()
    total_oo = (df['country'] == 'OO').sum()
    
    tr_match_pct = (tr_turkey_match / total_tr * 100) if total_tr > 0 else 0
    oo_match_pct = (oo_non_turkey_match / total_oo * 100) if total_oo > 0 else 0
    
    print(f"TR-Turkey eşleşme: {tr_turkey_match:,}/{total_tr:,} (%{tr_match_pct:.1f})")
    print(f"OO-NonTurkey eşleşme: {oo_non_turkey_match:,}/{total_oo:,} (%{oo_match_pct:.1f})")
    
    if tr_match_pct > 90 and oo_match_pct > 90:
        print(f"\n✅ SONUÇ: country sütunu company/Country ile %90+ uyumlu")
        print(f"   → country sütunu SİLİNEBİLİR (redundant)")
    elif tr_match_pct > 90 or oo_match_pct > 90:
        print(f"\n🤔 SONUÇ: country sütunu kısmen redundant")
        print(f"   → Daha detaylı analiz gerekli")
    else:
        print(f"\n💎 SONUÇ: country sütunu farklı bilgi içeriyor")
        print(f"   → country sütunu KORUNMALI")
    
    # Memory impact
    memory_mb = df['country'].memory_usage(deep=True) / 1024**2
    print(f"\n📦 MEMORY: {memory_mb:.2f} MB")
    
    return df

if __name__ == "__main__":
    result = analyze_country_column() 