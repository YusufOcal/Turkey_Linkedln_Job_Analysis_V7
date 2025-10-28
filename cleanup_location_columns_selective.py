import pandas as pd

def cleanup_location_columns_selective():
    """Kullanıcı isteği doğrultusunda belirli location sütunlarını sil"""
    
    print("🗑️ SELEKTİF LOCATION SÜTUNLARI TEMİZLEME")
    print("="*80)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_with_company_location.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # KALACAK SÜTUNLAR (Kullanıcı isteği)
    keep_columns = [
        'formattedLocation',
        'salary/location', 
        'jobWorkplaceTypes/0/localizedName',
        'jobWorkplaceTypes/0/localizedDescription',
        'company_desc_geographic_reach',
        'company/Country',  # Yeni oluşturduğumuz
        'company/City'      # Yeni oluşturduğumuz
    ]
    
    # SİLİNECEK SÜTUNLAR (Analiz sonucu)
    columns_to_delete = [
        # 🔴 KESINLIKLE SİLİNEBİLİR
        'merged_locationName',                    # formattedLocation ile %99.9 aynı
        'workplaceTypes/0',                       # localizedName ile aynı  
        'location/countryISOCode',                # country ile replaceable
        'country',                                # company/Country ile %99.8 redundant
        'jobWorkplaceTypes/0/entityUrn',         # ID field, gereksiz
        'jobWorkplaceTypes/0/workplaceTypeEnum',  # localizedName yeterli
        'merged_locationUrn',                     # ID field, gereksiz
        
        # 🟡 BÜYÜK İHTİMALLE SİLİNEBİLİR (Company Address)
        'company/companyAddress/addressCountry',  # extracted_country var
        'company/companyAddress/addressLocality', # extracted_city var
        'company/companyAddress/addressRegion',   # bölge detayı gereksiz
        'company/companyAddress/postalCode',      # posta kodu detayı gereksiz
        'company/companyAddress/streetAddress',   # adres detayı gereksiz
        'company/companyAddress/type'             # hep "PostalAddress"
    ]
    
    print(f"\n🟢 KALACAK SÜTUNLAR ({len(keep_columns)} adet):")
    print("-"*60)
    for i, col in enumerate(keep_columns, 1):
        if col in df.columns:
            memory_mb = df[col].memory_usage(deep=True) / 1024**2
            unique_count = df[col].nunique()
            null_pct = df[col].isnull().sum() / len(df) * 100
            print(f"   {i:2d}. {col}")
            print(f"       └─ Memory: {memory_mb:.2f} MB, Unique: {unique_count:,}, Null: %{null_pct:.1f}")
        else:
            print(f"   {i:2d}. {col} (BULUNAMADI)")
    
    print(f"\n🔴 SİLİNECEK SÜTUNLAR ({len(columns_to_delete)} adet):")
    print("-"*60)
    
    total_memory_saved = 0
    actually_deleted = []
    not_found = []
    
    for i, col in enumerate(columns_to_delete, 1):
        if col in df.columns:
            memory_mb = df[col].memory_usage(deep=True) / 1024**2
            total_memory_saved += memory_mb
            actually_deleted.append(col)
            print(f"   {i:2d}. ❌ {col}")
            print(f"       └─ Memory tasarruf: {memory_mb:.2f} MB")
        else:
            not_found.append(col)
            print(f"   {i:2d}. ⚠️  {col} (BULUNAMADI)")
    
    # Silme işlemini gerçekleştir
    print(f"\n🔄 SİLME İŞLEMİ:")
    print("-"*60)
    
    if actually_deleted:
        df_cleaned = df.drop(columns=actually_deleted)
        print(f"✅ {len(actually_deleted)} sütun başarıyla silindi:")
        for col in actually_deleted:
            print(f"   • {col}")
    else:
        df_cleaned = df
        print("❌ Silinecek sütun bulunamadı!")
    
    if not_found:
        print(f"\n⚠️  BULUNAMAYAN SÜTUNLAR ({len(not_found)} adet):")
        for col in not_found:
            print(f"   • {col}")
    
    # Sonuç özeti
    print(f"\n📊 TEMİZLEME SONUÇLARI:")
    print("="*60)
    print(f"📏 Önceki boyut: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    print(f"📏 Yeni boyut: {df_cleaned.shape[0]:,} satır, {df_cleaned.shape[1]:,} sütun")
    print(f"📉 Silinen sütun: {len(actually_deleted)} adet")
    print(f"💾 Memory tasarruf: {total_memory_saved:.2f} MB")
    
    # Kalan location sütunlarını kontrol et
    print(f"\n🗺️ KALAN LOCATION SÜTUNLARI:")
    print("-"*60)
    remaining_location_cols = []
    for col in df_cleaned.columns:
        if any(keyword in col.lower() for keyword in ['location', 'country', 'city', 'address', 'workplace', 'geographic']):
            remaining_location_cols.append(col)
    
    for i, col in enumerate(remaining_location_cols, 1):
        unique_count = df_cleaned[col].nunique()
        null_pct = df_cleaned[col].isnull().sum() / len(df_cleaned) * 100
        print(f"   {i:2d}. {col} (Unique: {unique_count:,}, Null: %{null_pct:.1f})")
    
    # Veri kalitesi kontrolü
    print(f"\n🔍 VERİ KALİTESİ KONTROLÜ:")
    print("-"*60)
    
    # Ana location sütunlarının durumu
    key_columns = ['company/Country', 'company/City', 'formattedLocation', 'jobWorkplaceTypes/0/localizedName']
    for col in key_columns:
        if col in df_cleaned.columns:
            filled = df_cleaned[col].notna().sum()
            pct = (filled / len(df_cleaned)) * 100
            print(f"✅ {col}: {filled:,}/{len(df_cleaned):,} (%{pct:.1f} dolu)")
    
    # Dataset'i kaydet
    print(f"\n💾 DATASET KAYDETME:")
    print("-"*60)
    
    output_filename = 'linkedin_jobs_dataset_location_cleaned.csv'
    df_cleaned.to_csv(output_filename, index=False)
    
    print(f"✅ Kaydedildi: {output_filename}")
    print(f"✅ Final boyut: {df_cleaned.shape[0]:,} satır, {df_cleaned.shape[1]:,} sütun")
    
    # Final özet
    print(f"\n🎯 FİNAL ÖZET:")
    print("="*50)
    print(f"✅ Kullanıcı talebine uygun olarak işlem tamamlandı")
    print(f"✅ {len(actually_deleted)} location sütunu silindi")
    print(f"✅ {len(remaining_location_cols)} location sütunu korundu")
    print(f"✅ {total_memory_saved:.2f} MB memory tasarrufu")
    print(f"✅ Dataset temizlendi ve kaydedildi")
    
    return df_cleaned, actually_deleted

if __name__ == "__main__":
    df_result, deleted_cols = cleanup_location_columns_selective() 