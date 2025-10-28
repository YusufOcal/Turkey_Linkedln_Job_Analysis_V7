import pandas as pd

def rename_extracted_columns():
    """extracted_country ve extracted_city sütunlarını yeniden isimlendir"""
    
    print("🔄 EXTRACTED SÜTUNLARI YENİDEN İSİMLENDİRME")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_with_country_city.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # Mevcut sütunları kontrol et
    if 'extracted_country' not in df.columns:
        print("❌ HATA: extracted_country sütunu bulunamadı!")
        return
    
    if 'extracted_city' not in df.columns:
        print("❌ HATA: extracted_city sütunu bulunamadı!")
        return
    
    print(f"\n📊 MEVCUT DURUM:")
    print("-"*50)
    print(f"• extracted_country: {df['extracted_country'].notna().sum():,} dolu kayıt")
    print(f"• extracted_city: {df['extracted_city'].notna().sum():,} dolu kayıt")
    
    # Sütun isimlerini değiştir
    df = df.rename(columns={
        'extracted_country': 'company/Country',
        'extracted_city': 'company/City'
    })
    
    print(f"\n🔄 İSİM DEĞİŞİKLİĞİ:")
    print("-"*50)
    print(f"✅ extracted_country → company/Country")
    print(f"✅ extracted_city → company/City")
    
    # Yeni durum
    print(f"\n📊 YENİ DURUM:")
    print("-"*50)
    print(f"• company/Country: {df['company/Country'].notna().sum():,} dolu kayıt")
    print(f"• company/City: {df['company/City'].notna().sum():,} dolu kayıt")
    
    # Örnekler göster
    print(f"\n📝 ÖRNEK DEĞERLER:")
    print("-"*50)
    
    print(f"🌍 TOP 5 ÜLKE (company/Country):")
    top_countries = df['company/Country'].value_counts().head(5)
    for i, (country, count) in enumerate(top_countries.items(), 1):
        pct = (count / df['company/Country'].notna().sum()) * 100
        print(f"   {i}. {country} ({count:,} kayıt, %{pct:.1f})")
    
    print(f"\n🏙️ TOP 5 ŞEHİR (company/City):")
    top_cities = df['company/City'].value_counts().head(5)
    for i, (city, count) in enumerate(top_cities.items(), 1):
        pct = (count / df['company/City'].notna().sum()) * 100
        print(f"   {i}. {city} ({count:,} kayıt, %{pct:.1f})")
    
    # Veri kalitesi kontrolü
    print(f"\n🔍 VERİ KALİTESİ KONTROLÜ:")
    print("-"*50)
    
    # Null kontrolü
    country_null = df['company/Country'].isnull().sum()
    city_null = df['company/City'].isnull().sum()
    
    print(f"• company/Country null: {country_null:,} (%{country_null/len(df)*100:.1f})")
    print(f"• company/City null: {city_null:,} (%{city_null/len(df)*100:.1f})")
    
    # Data type kontrolü
    print(f"• company/Country dtype: {df['company/Country'].dtype}")
    print(f"• company/City dtype: {df['company/City'].dtype}")
    
    # Benzersiz değer sayısı
    print(f"• company/Country unique: {df['company/Country'].nunique()}")
    print(f"• company/City unique: {df['company/City'].nunique()}")
    
    # Memory usage
    country_memory = df['company/Country'].memory_usage(deep=True) / 1024**2
    city_memory = df['company/City'].memory_usage(deep=True) / 1024**2
    print(f"• company/Country memory: {country_memory:.2f} MB")
    print(f"• company/City memory: {city_memory:.2f} MB")
    
    # Dataset'i kaydet
    print(f"\n💾 DATASET KAYDETME:")
    print("-"*50)
    
    output_filename = 'linkedin_jobs_dataset_with_company_location.csv'
    df.to_csv(output_filename, index=False)
    
    print(f"✅ Kaydedildi: {output_filename}")
    print(f"✅ Boyut: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    print(f"✅ Yeni sütun isimleri: company/Country, company/City")
    
    # Sütun listesi kontrolü
    print(f"\n📋 GÜNCEL SÜTUN LİSTESİ (Location ile ilgili):")
    print("-"*60)
    location_related = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in ['location', 'country', 'city', 'address', 'workplace', 'geographic']):
            location_related.append(col)
    
    for i, col in enumerate(location_related, 1):
        print(f"   {i:2d}. {col}")
    
    print(f"\n🎯 ÖZET:")
    print("="*50)
    print(f"✅ extracted_country → company/Country (başarılı)")
    print(f"✅ extracted_city → company/City (başarılı)")
    print(f"✅ {df['company/Country'].notna().sum():,} ülke kaydı korundu")
    print(f"✅ {df['company/City'].notna().sum():,} şehir kaydı korundu")
    print(f"✅ Dataset güncellendi ve kaydedildi")
    
    print(f"\n💭 SONRAKI ADIM:")
    print("-"*30)
    print(f"Artık diğer location sütunlarını silebiliriz!")
    print(f"Çünkü en değerli bilgiler company/Country ve company/City'de!")
    
    return df

if __name__ == "__main__":
    result = rename_extracted_columns() 