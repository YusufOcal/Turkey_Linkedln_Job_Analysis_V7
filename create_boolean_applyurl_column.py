import pandas as pd

def create_applyurl_boolean_and_cleanup():
    """applyURL boolean sütun oluştur ve orijinal sütunu sil"""
    
    print("🔄 APPLYURL BOOLEAN COLUMN CREATION & CLEANUP")
    print("="*60)
    
    # Dataset yükle (kategoriler eklenmiş olanı)
    df = pd.read_csv('linkedin_jobs_dataset_with_url_categories.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]} sütun")
    
    # Orijinal applyUrl sütununu kontrol et
    original_col = 'applyUrl'
    if original_col not in df.columns:
        print(f"❌ {original_col} sütunu bulunamadı!")
        return df
    
    print(f"🔍 {original_col} sütunu analizi:")
    total_rows = len(df)
    null_count = df[original_col].isna().sum()
    not_null_count = df[original_col].notna().sum()
    
    print(f"   📊 Toplam satır: {total_rows:,}")
    print(f"   ❌ NULL değerler: {null_count:,} (%{(null_count/total_rows)*100:.1f})")
    print(f"   ✅ Dolu değerler: {not_null_count:,} (%{(not_null_count/total_rows)*100:.1f})")
    
    # Boolean sütun oluştur
    print(f"\n🔧 Boolean sütun oluşturuluyor...")
    df['has_applyUrl'] = df[original_col].notna()
    
    # Sonuçları kontrol et
    true_count = df['has_applyUrl'].sum()
    false_count = (~df['has_applyUrl']).sum()
    
    print(f"✅ 'has_applyUrl' sütunu oluşturuldu:")
    print(f"   ✅ True değerler: {true_count:,} (%{(true_count/total_rows)*100:.1f})")
    print(f"   ❌ False değerler: {false_count:,} (%{(false_count/total_rows)*100:.1f})")
    
    # applyUrl sütununu sil
    print(f"\n🗑️ '{original_col}' sütunu siliniyor...")
    df_cleaned = df.drop(columns=[original_col])
    
    print(f"✅ Sütun silindi!")
    print(f"   📊 Önceki sütun sayısı: {df.shape[1]}")
    print(f"   📊 Sonraki sütun sayısı: {df_cleaned.shape[1]}")
    print(f"   📉 Azaltılan sütun: 1")
    
    # Final dataset özeti
    print(f"\n📈 FİNAL DATASET ÖZETİ:")
    print(f"   📊 Satır sayısı: {df_cleaned.shape[0]:,}")
    print(f"   📊 Sütun sayısı: {df_cleaned.shape[1]}")
    print(f"   ✅ has_applyUrl sütunu: Boolean (True/False)")
    print(f"   🗑️ applyUrl sütunu: Silindi")
    
    # Sütun listesi göster (son 10 sütun)
    print(f"\n📋 SON 10 SÜTUN:")
    last_columns = df_cleaned.columns[-10:]
    for i, col in enumerate(last_columns, 1):
        print(f"   {i}. {col}")
    
    # Dataset'i kaydet
    output_file = 'linkedin_jobs_dataset_final_cleaned.csv'
    print(f"\n💾 Dataset kaydediliyor: '{output_file}'")
    df_cleaned.to_csv(output_file, index=False)
    
    # Dosya boyutu kontrol et
    try:
        import os
        file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
        print(f"📁 Dosya boyutu: {file_size:.2f} MB")
    except:
        print(f"📁 Dosya kaydedildi")
    
    print(f"\n✅ İŞLEM TAMAMLANDI!")
    print(f"   📁 Çıktı dosyası: {output_file}")
    print(f"   🔧 has_applyUrl: Boolean sütun eklendi")
    print(f"   🗑️ applyUrl: Orijinal sütun silindi")
    
    # Son kontrol - boolean sütunu datatype'ını göster
    print(f"\n🔍 BOOLEAN SÜTUN DETAYLARI:")
    print(f"   📊 Sütun adı: has_applyUrl")
    print(f"   📊 Data type: {df_cleaned['has_applyUrl'].dtype}")
    print(f"   ✅ True sayısı: {df_cleaned['has_applyUrl'].sum():,}")
    print(f"   ❌ False sayısı: {(~df_cleaned['has_applyUrl']).sum():,}")
    print(f"   📊 Null değer: {df_cleaned['has_applyUrl'].isna().sum()}")
    
    return df_cleaned

if __name__ == "__main__":
    result_df = create_applyurl_boolean_and_cleanup() 