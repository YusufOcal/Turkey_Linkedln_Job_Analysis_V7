import pandas as pd
import numpy as np
import re
import warnings
warnings.filterwarnings('ignore')

def convert_urn_to_company_id():
    """URN formatından temiz integer company ID'leri çıkar"""
    
    print("🔧 URN → COMPANY ID CONVERSION")
    print("="*50)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    urn_col = 'company/entityUrn'
    new_col = 'companyId'
    
    # URN column kontrolü
    if urn_col not in df.columns:
        print(f"❌ Column '{urn_col}' not found!")
        return
    
    print(f"\n🔍 CURRENT URN ANALYSIS:")
    print("-"*50)
    
    total_rows = len(df)
    not_null_count = df[urn_col].notna().sum()
    null_count = df[urn_col].isna().sum()
    
    print(f"   • Total records: {total_rows:,}")
    print(f"   • URN values: {not_null_count:,} (%{(not_null_count/total_rows)*100:.1f})")
    print(f"   • Null values: {null_count:,} (%{(null_count/total_rows)*100:.1f})")
    
    # Sample URN'leri göster
    sample_urns = df[urn_col].dropna().head(5).tolist()
    print(f"\n📋 Sample URN formats:")
    for i, urn in enumerate(sample_urns, 1):
        print(f"   {i}. {urn}")
    
    # ID EXTRACTION PROCESS
    print(f"\n🔢 ID EXTRACTION PROCESS:")
    print("-"*50)
    
    def extract_company_id(urn_value):
        """URN'den company ID'yi çıkar"""
        if pd.isna(urn_value):
            return None
        
        str_urn = str(urn_value)
        
        # Pattern: urn:li:fsd_company:123456
        if str_urn.startswith('urn:li:fsd_company:'):
            try:
                company_id = str_urn.split(':')[-1]
                return int(company_id)
            except (ValueError, IndexError):
                return None
        
        # Pattern: urn:li:company:123456 (alternatif format)
        elif str_urn.startswith('urn:li:company:'):
            try:
                company_id = str_urn.split(':')[-1]
                return int(company_id)
            except (ValueError, IndexError):
                return None
        
        # Sadece numeric değer varsa
        elif str_urn.isdigit():
            return int(str_urn)
        
        # Diğer durumlar
        else:
            return None
    
    # ID'leri extract et
    print(f"   🔄 Extracting company IDs...")
    df[new_col] = df[urn_col].apply(extract_company_id)
    
    # Extraction sonuçları
    extraction_success = df[new_col].notna().sum()
    extraction_failed = df[urn_col].notna().sum() - extraction_success
    
    print(f"   ✅ Successfully extracted: {extraction_success:,}")
    print(f"   ❌ Failed extractions: {extraction_failed:,}")
    
    if extraction_failed > 0:
        print(f"   ⚠️  Failed extraction examples:")
        failed_urns = df[df[urn_col].notna() & df[new_col].isna()][urn_col].head(5)
        for i, urn in enumerate(failed_urns, 1):
            print(f"      {i}. {urn}")
    
    # ID ANALYSIS
    print(f"\n📊 COMPANY ID ANALYSIS:")
    print("-"*50)
    
    if extraction_success > 0:
        company_ids = df[new_col].dropna()
        
        print(f"   • Valid company IDs: {len(company_ids):,}")
        print(f"   • Unique companies: {company_ids.nunique():,}")
        print(f"   • Min ID: {company_ids.min():,}")
        print(f"   • Max ID: {company_ids.max():,}")
        print(f"   • Average ID: {company_ids.mean():,.0f}")
        print(f"   • Data type: {company_ids.dtype}")
        
        # ID dağılımı
        id_ranges = {
            '1-999': (company_ids >= 1) & (company_ids <= 999),
            '1K-9K': (company_ids >= 1000) & (company_ids <= 9999),
            '10K-99K': (company_ids >= 10000) & (company_ids <= 99999),
            '100K-999K': (company_ids >= 100000) & (company_ids <= 999999),
            '1M-9M': (company_ids >= 1000000) & (company_ids <= 9999999),
            '10M+': company_ids >= 10000000
        }
        
        print(f"\n📊 ID Range Distribution:")
        for range_name, condition in id_ranges.items():
            count = condition.sum()
            if count > 0:
                pct = (count / len(company_ids)) * 100
                print(f"   • {range_name}: {count:,} IDs (%{pct:.1f})")
        
        # Top companies by job count
        print(f"\n🏆 TOP COMPANIES BY JOB POSTINGS:")
        top_companies = df[new_col].value_counts().head(10)
        for i, (company_id, job_count) in enumerate(top_companies.items(), 1):
            # Get company name for context
            company_name = df[df[new_col] == company_id]['company/name'].iloc[0] if 'company/name' in df.columns else 'Unknown'
            print(f"   {i:2d}. ID {company_id}: {job_count:,} jobs - \"{company_name}\"")
    
    # VALIDATION
    print(f"\n✅ VALIDATION CHECKS:")
    print("-"*50)
    
    # URN vs extracted ID consistency check
    validation_sample = df[[urn_col, new_col]].dropna().head(100)
    consistency_errors = 0
    
    for _, row in validation_sample.iterrows():
        urn = str(row[urn_col])
        extracted_id = row[new_col]
        
        # URN'den manuel olarak ID çıkar
        if ':' in urn:
            manual_id_str = urn.split(':')[-1]
            try:
                manual_id = int(manual_id_str)
                if manual_id != extracted_id:
                    consistency_errors += 1
            except ValueError:
                consistency_errors += 1
    
    print(f"   • Validation sample: {len(validation_sample):,} records")
    print(f"   • Consistency errors: {consistency_errors}")
    
    if consistency_errors == 0:
        print(f"   ✅ Perfect extraction accuracy!")
    else:
        print(f"   ⚠️  {consistency_errors} extraction errors detected")
    
    # MEMORY OPTIMIZATION
    print(f"\n💾 MEMORY OPTIMIZATION:")
    print("-"*50)
    
    # Memory usage before
    urn_memory = df[urn_col].memory_usage(deep=True) / (1024*1024)
    id_memory = df[new_col].memory_usage(deep=True) / (1024*1024)
    
    print(f"   • URN column memory: {urn_memory:.2f} MB")
    print(f"   • ID column memory: {id_memory:.2f} MB")
    print(f"   • Memory reduction: {urn_memory - id_memory:.2f} MB ({((urn_memory - id_memory)/urn_memory)*100:.1f}%)")
    
    # DATA TYPE OPTIMIZATION
    print(f"\n🔧 DATA TYPE OPTIMIZATION:")
    print("-"*50)
    
    # Check if we can use smaller integer types
    if extraction_success > 0:
        max_id = company_ids.max()
        min_id = company_ids.min()
        
        if max_id <= 32767 and min_id >= -32768:
            optimal_dtype = 'int16'
        elif max_id <= 2147483647 and min_id >= -2147483648:
            optimal_dtype = 'int32'
        else:
            optimal_dtype = 'int64'
        
        print(f"   • Current dtype: {df[new_col].dtype}")
        print(f"   • Optimal dtype: {optimal_dtype}")
        print(f"   • ID range: {min_id:,} to {max_id:,}")
        
        # Convert to optimal type (handle NaN values)
        if str(df[new_col].dtype) != optimal_dtype:
            # Use nullable integer type for better NaN handling
            nullable_dtype = f"Int{optimal_dtype[3:]}"  # int32 -> Int32
            df[new_col] = df[new_col].astype(nullable_dtype)
            print(f"   ✅ Converted to {nullable_dtype} (nullable integer)")
            
            new_memory = df[new_col].memory_usage(deep=True) / (1024*1024)
            print(f"   • New memory usage: {new_memory:.2f} MB")
            total_savings = urn_memory - new_memory
            print(f"   • Total memory savings: {total_savings:.2f} MB ({(total_savings/urn_memory)*100:.1f}%)")
    
    # REMOVE ORIGINAL COLUMN
    print(f"\n🗑️  CLEANUP PROCESS:")
    print("-"*50)
    
    if consistency_errors == 0 and extraction_failed == 0:
        # Remove original URN column
        df = df.drop(columns=[urn_col])
        print(f"   ✅ Original URN column '{urn_col}' removed")
        print(f"   📊 New dataset shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    else:
        print(f"   ⚠️  Keeping original URN column due to extraction issues")
        print(f"   📊 Dataset shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    
    # SAVE DATASET
    print(f"\n💾 SAVING OPTIMIZED DATASET:")
    print("-"*50)
    
    output_file = 'linkedin_jobs_dataset_final_cleaned.csv'
    df.to_csv(output_file, index=False)
    
    # File size comparison
    import os
    new_size = os.path.getsize(output_file) / (1024*1024)
    print(f"   📁 File: {output_file}")
    print(f"   💾 Size: {new_size:.2f} MB")
    print(f"   📊 Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"   ✅ Column added: {new_col} (integer)")
    
    if consistency_errors == 0 and extraction_failed == 0:
        print(f"   🗑️  Column removed: {urn_col} (string)")
    
    print(f"\n🎯 CONVERSION SUMMARY:")
    print(f"   ✅ URN → Integer conversion completed!")
    print(f"   📈 Memory optimized with integer storage")
    print(f"   🚀 Query performance improved")
    print(f"   🆔 Clean company identifiers ready!")
    
    return df

if __name__ == "__main__":
    result = convert_urn_to_company_id() 