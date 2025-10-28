import pandas as pd
import numpy as np
import re
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

def analyze_following_state_entityUrn():
    """company/followingState/entityUrn sütunu ne anlama geliyor? Detaylı analiz"""
    
    print("🔍 COMPANY/FOLLOWINGSTATE/ENTITYURN ANALYSIS")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    col_name = 'company/followingState/entityUrn'
    
    # Sütun var mı kontrol et
    if col_name not in df.columns:
        print(f"❌ Column '{col_name}' not found!")
        print("Available columns with 'following' or 'state':")
        following_cols = [col for col in df.columns if 'following' in col.lower() or 'state' in col.lower()]
        for col in following_cols:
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
    
    # SAMPLE VALUES ANALYSIS
    print(f"\n🔍 SAMPLE VALUES ANALYSIS:")
    print("-"*50)
    
    if not_null_count > 0:
        sample_values = df[col_name].dropna().head(10).tolist()
        print(f"📋 Sample values:")
        for i, value in enumerate(sample_values, 1):
            print(f"   {i:2d}. {value}")
        
        # VALUE FREQUENCY ANALYSIS
        print(f"\n📊 VALUE FREQUENCY ANALYSIS:")
        value_counts = df[col_name].value_counts().head(20)
        total_non_null = not_null_count
        
        for i, (value, count) in enumerate(value_counts.items(), 1):
            percentage = (count / total_non_null) * 100
            print(f"   {i:2d}. \"{value}\": {count:,} times (%{percentage:.1f})")
    
    # PATTERN ANALYSIS
    print(f"\n🧩 PATTERN ANALYSIS:")
    print("-"*50)
    
    # Pattern detection
    patterns = {}
    urn_components = {}
    non_urn_values = []
    
    for value in df[col_name].dropna().head(1000):  # İlk 1000 değeri analiz et
        str_value = str(value)
        
        # URN pattern kontrolü
        if str_value.startswith('urn:'):
            parts = str_value.split(':')
            pattern_key = ':'.join(['urn'] + ['*'] * (len(parts) - 1))
            patterns[pattern_key] = patterns.get(pattern_key, 0) + 1
            
            # URN bileşenlerini analiz et
            if len(parts) >= 4:
                namespace = parts[1]  # li
                entity_type = parts[2]  # followingState, company, etc.
                entity_id = parts[3]  # ID
                
                urn_components['namespace'] = urn_components.get('namespace', [])
                urn_components['entity_type'] = urn_components.get('entity_type', [])
                urn_components['entity_id'] = urn_components.get('entity_id', [])
                
                urn_components['namespace'].append(namespace)
                urn_components['entity_type'].append(entity_type)
                urn_components['entity_id'].append(entity_id)
        else:
            # Non-URN values
            non_urn_values.append(str_value)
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
    
    # Non-URN values analysis
    if non_urn_values:
        print(f"\n📝 NON-URN VALUES ANALYSIS:")
        non_urn_counter = Counter(non_urn_values)
        print(f"   📊 Most common non-URN values:")
        for value, count in non_urn_counter.most_common(10):
            print(f"      • \"{value}\": {count} times")
    
    # BUSINESS CONTEXT ANALYSIS
    print(f"\n💼 BUSINESS CONTEXT ANALYSIS:")
    print("-"*50)
    
    print(f"🎯 What is followingState?")
    print(f"   • Following State = User's relationship with company")
    print(f"   • LinkedIn tracking: Is user following this company?")
    print(f"   • Possible values: following, not_following, unknown")
    print(f"   • EntityUrn: Identifier for the following relationship")
    
    # Value interpretation
    if not_null_count > 0:
        print(f"\n🔍 VALUE INTERPRETATION:")
        
        # Check for common following state patterns
        following_keywords = ['following', 'not_following', 'unknown', 'pending']
        for keyword in following_keywords:
            keyword_count = df[col_name].str.contains(keyword, case=False, na=False).sum()
            if keyword_count > 0:
                percentage = (keyword_count / total_rows) * 100
                print(f"   • Contains '{keyword}': {keyword_count:,} records (%{percentage:.1f})")
    
    # CORRELATION WITH COMPANY DATA
    print(f"\n🔗 CORRELATION WITH COMPANY DATA:")
    print("-"*50)
    
    # Company ID ile correlation (eğer varsa)
    if 'companyId' in df.columns:
        # Her company için following state distribution
        company_following_analysis = df.groupby('companyId')[col_name].apply(list).head(10)
        
        print(f"📊 Sample Company Following States:")
        for company_id, following_states in company_following_analysis.items():
            unique_states = list(set([str(s) for s in following_states if pd.notna(s)]))
            if unique_states:
                print(f"   • Company {company_id}: {len(following_states)} jobs, states: {unique_states[:3]}")
    
    # Company name ile correlation
    company_name_cols = [col for col in df.columns if 'company' in col.lower() and 'name' in col.lower()]
    if company_name_cols:
        name_col = company_name_cols[0]
        print(f"\n🏢 Following State by Company Name (sample):")
        
        company_following_sample = df[[name_col, col_name]].dropna().head(10)
        for _, row in company_following_sample.iterrows():
            company_name = row[name_col]
            following_state = row[col_name]
            print(f"   • \"{company_name[:30]}...\": {following_state}")
    
    # DATA CONSISTENCY CHECK
    print(f"\n✅ DATA CONSISTENCY CHECK:")
    print("-"*50)
    
    # Check if all URNs are followingState URNs
    if not_null_count > 0:
        following_state_urns = df[col_name].str.contains('followingState', case=False, na=False).sum()
        company_urns = df[col_name].str.contains('company', case=False, na=False).sum()
        
        print(f"   • followingState URNs: {following_state_urns:,}")
        print(f"   • company URNs: {company_urns:,}")
        print(f"   • Other URN types: {not_null_count - following_state_urns - company_urns:,}")
        
        if following_state_urns > 0:
            print(f"   ✅ Contains followingState entities")
        else:
            print(f"   ⚠️  No followingState entities found")
    
    # PRIVACY & USER CONTEXT
    print(f"\n🔒 PRIVACY & USER CONTEXT:")
    print("-"*50)
    
    print(f"💡 LinkedIn Context:")
    print(f"   • This column tracks user-company following relationships")
    print(f"   • Personal data: Shows if job seeker follows companies")
    print(f"   • May indicate user preferences and interests")
    print(f"   • Could be used for personalized job recommendations")
    
    # BUSINESS VALUE ANALYSIS
    print(f"\n📈 BUSINESS VALUE ANALYSIS:")
    print("-"*50)
    
    completeness = (not_null_count / total_rows) * 100
    
    if completeness >= 80:
        print(f"✅ HIGH completeness ({completeness:.1f}%) - Valuable for analysis")
    elif completeness >= 50:
        print(f"⚠️  MEDIUM completeness ({completeness:.1f}%) - Limited value")
    else:
        print(f"❌ LOW completeness ({completeness:.1f}%) - Minimal value")
    
    print(f"\n🎯 POTENTIAL USE CASES:")
    print(f"   • User engagement analysis")
    print(f"   • Company popularity metrics")
    print(f"   • Job recommendation personalization")
    print(f"   • User interest profiling")
    print(f"   • Company brand awareness measurement")
    
    # RECOMMENDATIONS
    print(f"\n💡 RECOMMENDATIONS:")
    print("-"*50)
    
    if completeness < 30:
        print(f"   🗑️  Consider removing: Low completeness, minimal value")
    elif unique_count <= 10:
        print(f"   🔄 Convert to categorical: Limited unique values")
    else:
        print(f"   📊 Keep for analysis: Good completeness and diversity")
        print(f"   🔧 Consider extracting following state boolean")
    
    return df

if __name__ == "__main__":
    result = analyze_following_state_entityUrn() 