import pandas as pd
import os

def delete_redundant_workplace_description():
    """localizedDescription sütununu sil - redundant data"""
    
    print("🗑️  REDUNDANT WORKPLACE DESCRIPTION SÜTUNU SİLME")
    print("="*65)
    
    # Dataset yükle
    input_file = 'linkedin_jobs_dataset_location_cleaned.csv'
    output_file = 'linkedin_jobs_dataset_workplace_optimized.csv'
    
    df = pd.read_csv(input_file)
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    target_col = 'jobWorkplaceTypes/0/localizedDescription'
    keep_col = 'jobWorkplaceTypes/0/localizedName'
    
    # Validation - sütun var mı?
    if target_col not in df.columns:
        print(f"❌ HATA: {target_col} sütunu bulunamadı!")
        return
    
    if keep_col not in df.columns:
        print(f"❌ HATA: {keep_col} sütunu bulunamadı!")
        return
    
    # Pre-deletion analysis
    print(f"\n📊 PRE-DELETION ANALİZ:")
    print(f"   • Silinecek sütun: {target_col}")
    print(f"   • Tutulacak sütun: {keep_col}")
    
    # Memory analysis
    target_memory = df[target_col].memory_usage(deep=True) / 1024**2
    keep_memory = df[keep_col].memory_usage(deep=True) / 1024**2
    total_dataset_memory = df.memory_usage(deep=True).sum() / 1024**2
    
    print(f"\n💾 MEMORY ANALİZİ:")
    print(f"   • {target_col} memory: {target_memory:.2f} MB")
    print(f"   • {keep_col} memory: {keep_memory:.2f} MB") 
    print(f"   • Total dataset memory: {total_dataset_memory:.2f} MB")
    print(f"   • Silinecek memory: {target_memory:.2f} MB (%{target_memory/total_dataset_memory*100:.1f})")
    
    # Value analysis
    print(f"\n📈 DEĞER ANALİZİ:")
    target_unique = df[target_col].nunique()
    keep_unique = df[keep_col].nunique()
    target_nulls = df[target_col].isnull().sum()
    keep_nulls = df[keep_col].isnull().sum()
    
    print(f"   • {target_col}:")
    print(f"     - Unique values: {target_unique}")
    print(f"     - Null count: {target_nulls}")
    print(f"   • {keep_col}:")
    print(f"     - Unique values: {keep_unique}")
    print(f"     - Null count: {keep_nulls}")
    
    # Show final mapping for record
    print(f"\n🔗 FINAL MAPPING (for record):")
    combinations = df[[keep_col, target_col]].drop_duplicates()
    for idx, row in combinations.iterrows():
        name = row[keep_col] if pd.notna(row[keep_col]) else 'NULL'
        desc = row[target_col] if pd.notna(row[target_col]) else 'NULL'
        print(f"   • \"{name}\" → \"{desc}\"")
    
    # DELETE COLUMN
    print(f"\n🗑️  SÜTUN SİLİNİYOR...")
    df_cleaned = df.drop(columns=[target_col])
    
    print(f"✅ Sütun silindi!")
    print(f"   • Önceki boyut: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    print(f"   • Yeni boyut: {df_cleaned.shape[0]:,} satır, {df_cleaned.shape[1]:,} sütun")
    print(f"   • Silinen sütun sayısı: 1")
    
    # Memory optimization for kept column
    print(f"\n⚡ MEMORY OPTİMİZASYONU:")
    original_keep_memory = df_cleaned[keep_col].memory_usage(deep=True) / 1024**2
    df_cleaned[keep_col] = df_cleaned[keep_col].astype('category')
    optimized_keep_memory = df_cleaned[keep_col].memory_usage(deep=True) / 1024**2
    keep_savings = original_keep_memory - optimized_keep_memory
    
    print(f"   • {keep_col} categorical conversion:")
    print(f"     - Öncesi: {original_keep_memory:.2f} MB")
    print(f"     - Sonrası: {optimized_keep_memory:.2f} MB")
    print(f"     - Tasarruf: {keep_savings:.2f} MB (%{keep_savings/original_keep_memory*100:.1f})")
    
    # Total savings calculation
    new_dataset_memory = df_cleaned.memory_usage(deep=True).sum() / 1024**2
    total_savings = total_dataset_memory - new_dataset_memory
    
    print(f"\n💰 TOPLAM TASARRUF:")
    print(f"   • Dataset öncesi: {total_dataset_memory:.2f} MB")
    print(f"   • Dataset sonrası: {new_dataset_memory:.2f} MB")
    print(f"   • Toplam tasarruf: {total_savings:.2f} MB (%{total_savings/total_dataset_memory*100:.1f})")
    
    # Save cleaned dataset
    print(f"\n💾 DATASET KAYIT EDİLİYOR...")
    df_cleaned.to_csv(output_file, index=False)
    
    # File size comparison
    input_size = os.path.getsize(input_file) / 1024**2
    output_size = os.path.getsize(output_file) / 1024**2
    file_savings = input_size - output_size
    
    print(f"✅ Dataset kaydedildi: {output_file}")
    print(f"   • Input file: {input_size:.2f} MB")
    print(f"   • Output file: {output_size:.2f} MB")
    print(f"   • File size tasarruf: {file_savings:.2f} MB (%{file_savings/input_size*100:.1f})")
    
    # Final validation
    print(f"\n✅ FINAL VALİDASYON:")
    df_test = pd.read_csv(output_file)
    print(f"   • Saved dataset: {df_test.shape[0]:,} satır, {df_test.shape[1]:,} sütun")
    print(f"   • {target_col} exists: {target_col in df_test.columns}")
    print(f"   • {keep_col} exists: {keep_col in df_test.columns}")
    
    if keep_col in df_test.columns:
        print(f"   • {keep_col} unique values: {df_test[keep_col].nunique()}")
        print(f"   • {keep_col} null count: {df_test[keep_col].isnull().sum()}")
        
        print(f"\n📊 KALAN WORKPLACE VALUES:")
        value_counts = df_test[keep_col].value_counts()
        for value, count in value_counts.items():
            pct = (count / len(df_test) * 100)
            print(f"   • {value}: {count:,} (%{pct:.1f})")
    
    print(f"\n🎯 ÖZET:")
    print(f"   ✅ Redundant localizedDescription sütunu silindi")
    print(f"   ✅ Analytics için ideal localizedName korundu")
    print(f"   ✅ Categorical optimization uygulandı")
    print(f"   ✅ {total_savings:.2f} MB memory tasarrufu")
    print(f"   ✅ Data integrity korundu")
    
    return df_cleaned

if __name__ == "__main__":
    result = delete_redundant_workplace_description() 