import pandas as pd
import numpy as np
import re
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

def analyze_company_entityUrn():
    """company/entityUrn sütunu ne anlama geliyor? Detaylı analiz"""
    
    print("🔍 COMPANY/ENTITYURN COLUMN ANALYSIS")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    col_name = 'company/entityUrn'
    
    # Sütun var mı kontrol et
    if col_name not in df.columns:
        print(f"❌ Column '{col_name}' not found!")
        print("Available columns with 'entity' or 'urn':")
        entity_cols = [col for col in df.columns if 'entity' in col.lower() or 'urn' in col.lower()]
        for col in entity_cols:
            print(f"   • {col}")
        return
    
    # VERİ KALİTESİ ANALİZİ
    print(f"\n📊 DATA QUALITY ANALYSIS:")
    print("-"*50)
    
    total_rows = len(df)
    not_null_count = df[col_name].notna().sum()
    null_count = df[col_name].isna().sum()
    unique_count = df[col_name].nunique()
    
    print(f"   • Total records: {total_rows:,}")
    print(f"   • Non-null values: {not_null_count:,} (%{(not_null_count/total_rows)*100:.1f})")
    print(f"   • Null values: {null_count:,} (%{(null_count/total_rows)*100:.1f})")
    print(f"   • Unique values: {unique_count:,}")
    print(f"   • Data type: {df[col_name].dtype}")
    
    if unique_count > 0:
        uniqueness_ratio = unique_count / not_null_count
        print(f"   • Uniqueness ratio: {uniqueness_ratio:.3f}")
        
        if uniqueness_ratio > 0.95:
            print("   🎯 HIGH UNIQUENESS - Likely identifier/key column")
        elif uniqueness_ratio > 0.7:
            print("   📊 MEDIUM UNIQUENESS - Possible identifier with duplicates")
        else:
            print("   🔄 LOW UNIQUENESS - Categorical/grouping column")
    
    # PATTERN ANALYSIS
    print(f"\n🔍 PATTERN ANALYSIS:")
    print("-"*50)
    
    # Sample değerleri göster
    sample_values = df[col_name].dropna().head(10).tolist()
    print(f"📋 Sample values:")
    for i, value in enumerate(sample_values, 1):
        print(f"   {i:2d}. {value}")
    
    # URN pattern analizi
    print(f"\n🧩 URN STRUCTURE ANALYSIS:")
    
    # Pattern detection
    patterns = {}
    urn_components = {}
    
    for value in df[col_name].dropna().head(1000):  # İlk 1000 değeri analiz et
        str_value = str(value)
        
        # URN pattern: urn:li:company:123456
        if str_value.startswith('urn:'):
            parts = str_value.split(':')
            pattern_key = ':'.join(['urn'] + ['*'] * (len(parts) - 1))
            patterns[pattern_key] = patterns.get(pattern_key, 0) + 1
            
            # URN bileşenlerini analiz et
            if len(parts) >= 4:
                namespace = parts[1]  # li
                entity_type = parts[2]  # company
                entity_id = parts[3]  # 123456
                
                urn_components['namespace'] = urn_components.get('namespace', [])
                urn_components['entity_type'] = urn_components.get('entity_type', [])
                urn_components['entity_id'] = urn_components.get('entity_id', [])
                
                urn_components['namespace'].append(namespace)
                urn_components['entity_type'].append(entity_type)
                urn_components['entity_id'].append(entity_id)
        else:
            # Non-URN pattern
            patterns['non_urn'] = patterns.get('non_urn', 0) + 1
    
    print(f"📊 Pattern distribution:")
    for pattern, count in sorted(patterns.items(), key=lambda x: x[1], reverse=True):
        print(f"   • {pattern}: {count} occurrences")
    
    # URN bileşen analizi
    if urn_components:
        print(f"\n🧬 URN COMPONENTS BREAKDOWN:")
        
        for component_name, component_values in urn_components.items():
            unique_values = list(set(component_values))
            print(f"   📋 {component_name.upper()}:")
            value_counts = Counter(component_values)
            for value, count in value_counts.most_common(10):
                print(f"      • {value}: {count} times")
            if len(unique_values) > 10:
                print(f"      ... and {len(unique_values) - 10} more unique values")
    
    # ENTITY ID ANALYSIS
    print(f"\n🔢 ENTITY ID ANALYSIS:")
    print("-"*50)
    
    entity_ids = []
    for value in df[col_name].dropna():
        str_value = str(value)
        if str_value.startswith('urn:li:company:'):
            entity_id = str_value.split(':')[-1]
            try:
                entity_ids.append(int(entity_id))
            except ValueError:
                pass  # Numeric olmayan ID'ler varsa
    
    if entity_ids:
        print(f"   • Numeric entity IDs found: {len(entity_ids):,}")
        print(f"   • Min ID: {min(entity_ids):,}")
        print(f"   • Max ID: {max(entity_ids):,}")
        print(f"   • ID range span: {max(entity_ids) - min(entity_ids):,}")
        print(f"   • Average ID: {np.mean(entity_ids):,.0f}")
        
        # ID dağılımı
        id_ranges = {
            '1-999': sum(1 for x in entity_ids if 1 <= x <= 999),
            '1K-9K': sum(1 for x in entity_ids if 1000 <= x <= 9999),
            '10K-99K': sum(1 for x in entity_ids if 10000 <= x <= 99999),
            '100K-999K': sum(1 for x in entity_ids if 100000 <= x <= 999999),
            '1M-9M': sum(1 for x in entity_ids if 1000000 <= x <= 9999999),
            '10M+': sum(1 for x in entity_ids if x >= 10000000)
        }
        
        print(f"\n📊 ID Range Distribution:")
        for range_name, count in id_ranges.items():
            if count > 0:
                pct = (count / len(entity_ids)) * 100
                print(f"   • {range_name}: {count:,} IDs (%{pct:.1f})")
    
    # BUSINESS CONTEXT ANALYSIS
    print(f"\n💼 BUSINESS CONTEXT ANALYSIS:")
    print("-"*50)
    
    print(f"🎯 What is entityUrn?")
    print(f"   • URN = Uniform Resource Name")
    print(f"   • LinkedIn's internal identifier system")
    print(f"   • Format: urn:li:entity_type:entity_id")
    print(f"   • Purpose: Unique identification of LinkedIn entities")
    
    print(f"\n🏢 Company Entity Analysis:")
    if 'urn:li:company:' in str(df[col_name].dropna().iloc[0] if not_null_count > 0 else ''):
        print(f"   ✅ Confirmed: These are LinkedIn Company URNs")
        print(f"   • Each URN uniquely identifies a company on LinkedIn")
        print(f"   • Format: urn:li:company:[company_id]")
        print(f"   • Used for API calls and internal references")
        print(f"   • Stable identifier (doesn't change like company names)")
    
    # COMPANY NAME CORRELATION
    print(f"\n🔗 CORRELATION WITH OTHER COLUMNS:")
    print("-"*50)
    
    # Company name ile correlation
    company_name_cols = [col for col in df.columns if 'company' in col.lower() and 'name' in col.lower()]
    if company_name_cols:
        print(f"📊 Company name columns found:")
        for col in company_name_cols:
            non_null_both = df[[col_name, col]].dropna()
            if len(non_null_both) > 0:
                print(f"   • {col}: {len(non_null_both):,} records have both URN and name")
        
        # Sample correlation check
        if len(company_name_cols) > 0 and len(non_null_both) > 0:
            print(f"\n🔍 Sample URN ↔ Company Name mapping:")
            sample_mapping = df[[col_name, company_name_cols[0]]].dropna().head(5)
            for _, row in sample_mapping.iterrows():
                urn = row[col_name]
                name = row[company_name_cols[0]]
                # Extract company ID from URN
                if 'urn:li:company:' in str(urn):
                    company_id = str(urn).split(':')[-1]
                    print(f"   • ID {company_id} → \"{name}\"")
    
    # UNIQUENESS vs COMPANY NAMES
    print(f"\n🆔 IDENTIFIER ANALYSIS:")
    print("-"*50)
    
    print(f"📈 Uniqueness comparison:")
    print(f"   • EntityUrn unique count: {df[col_name].nunique():,}")
    
    if company_name_cols:
        for col in company_name_cols[:2]:  # İlk 2 company name column
            unique_names = df[col].nunique()
            print(f"   • {col} unique count: {unique_names:,}")
    
    # URN'ler arasında duplicate var mı?
    if not_null_count > 0:
        duplicate_urns = df[col_name].value_counts()
        duplicates = duplicate_urns[duplicate_urns > 1]
        
        if len(duplicates) > 0:
            print(f"\n🔄 DUPLICATE URN ANALYSIS:")
            print(f"   • URNs with duplicates: {len(duplicates):,}")
            print(f"   • Total duplicate records: {duplicates.sum() - len(duplicates):,}")
            print(f"   • Most frequent URN appears: {duplicates.iloc[0]} times")
            print(f"   📊 Top duplicate URNs:")
            for urn, count in duplicates.head(5).items():
                print(f"      • {urn}: {count} times")
        else:
            print(f"\n✅ NO DUPLICATES: Each URN appears exactly once")
            print(f"   • Perfect 1:1 mapping between URN and records")
    
    # API CONTEXT
    print(f"\n🔌 LINKEDIN API CONTEXT:")
    print("-"*50)
    print(f"💡 How entityUrn is used:")
    print(f"   • LinkedIn API endpoint identification")
    print(f"   • Company profile direct access")
    print(f"   • Cross-reference with other LinkedIn data")
    print(f"   • Stable identifier for data joins")
    print(f"   • Example API call: GET /companies/urn:li:company:123456")
    
    # DATA QUALITY RECOMMENDATIONS
    print(f"\n📋 DATA QUALITY RECOMMENDATIONS:")
    print("-"*50)
    
    completeness = (not_null_count / total_rows) * 100
    
    if completeness >= 95:
        print(f"✅ EXCELLENT completeness ({completeness:.1f}%)")
    elif completeness >= 80:
        print(f"⚠️  GOOD completeness ({completeness:.1f}%) - Some missing data")
    else:
        print(f"❌ POOR completeness ({completeness:.1f}%) - Significant missing data")
    
    if unique_count == not_null_count:
        print(f"✅ PERFECT uniqueness - Each URN is unique")
    else:
        print(f"⚠️  DUPLICATE URNs detected - May indicate data issues")
    
    print(f"\n🎯 BUSINESS VALUE:")
    print(f"   • Primary key for company identification")
    print(f"   • Enables LinkedIn API integration")
    print(f"   • Stable reference for data joining")
    print(f"   • Company profile direct linking")
    
    return df

if __name__ == "__main__":
    result = analyze_company_entityUrn() 