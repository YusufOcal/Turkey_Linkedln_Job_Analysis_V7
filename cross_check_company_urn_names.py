import pandas as pd
import numpy as np
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

def cross_check_company_urn_names():
    """company/entityUrn ile company name'leri karşılaştır - tutarlılık kontrolü"""
    
    print("🔍 COMPANY URN ↔ NAME CONSISTENCY CHECK")
    print("="*60)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    urn_col = 'company/entityUrn'
    
    # Company name columns'ları bul
    company_cols = [col for col in df.columns if 'company' in col.lower() and ('name' in col.lower() or 'universal' in col.lower())]
    print(f"\n📋 Company columns found:")
    for col in company_cols:
        print(f"   • {col}")
    
    if not company_cols:
        print("❌ No company name columns found!")
        return
    
    # Her company name column için ayrı analiz
    for name_col in company_cols:
        print(f"\n" + "="*60)
        print(f"🔍 ANALYZING: {urn_col} ↔ {name_col}")
        print("="*60)
        
        # Both columns not null olan records
        both_not_null = df[[urn_col, name_col]].dropna()
        print(f"📊 Records with both URN and name: {len(both_not_null):,}")
        
        if len(both_not_null) == 0:
            print("❌ No records with both values!")
            continue
        
        # URN → Name mapping analysis
        print(f"\n🔗 URN → NAME MAPPING ANALYSIS:")
        
        # Group by URN and check if name is consistent
        urn_name_mapping = both_not_null.groupby(urn_col)[name_col].apply(list).to_dict()
        
        consistent_mappings = 0
        inconsistent_mappings = 0
        inconsistent_details = []
        
        for urn, names in urn_name_mapping.items():
            unique_names = list(set(names))
            if len(unique_names) == 1:
                consistent_mappings += 1
            else:
                inconsistent_mappings += 1
                inconsistent_details.append({
                    'urn': urn,
                    'names': unique_names,
                    'count': len(names)
                })
        
        print(f"   ✅ Consistent URN→Name mappings: {consistent_mappings:,}")
        print(f"   ❌ Inconsistent URN→Name mappings: {inconsistent_mappings:,}")
        
        if inconsistent_mappings > 0:
            print(f"\n🚨 DATA CONSISTENCY ISSUES DETECTED!")
            print(f"   • {inconsistent_mappings} URNs map to multiple company names")
            
            print(f"\n📊 Top Inconsistent Mappings:")
            # Sort by count (most problematic first)
            inconsistent_details.sort(key=lambda x: x['count'], reverse=True)
            
            for i, issue in enumerate(inconsistent_details[:10], 1):
                urn = issue['urn']
                names = issue['names']
                count = issue['count']
                
                # Extract company ID from URN
                company_id = urn.split(':')[-1] if ':' in urn else urn
                
                print(f"\n   {i:2d}. 🏢 Company ID: {company_id} ({count} records)")
                print(f"       URN: {urn}")
                print(f"       Multiple Names Detected:")
                for j, name in enumerate(names, 1):
                    name_count = both_not_null[both_not_null[urn_col] == urn][name_col].value_counts().get(name, 0)
                    print(f"          {j}. \"{name}\" ({name_count} times)")
        
        # Reverse check: Name → URN mapping
        print(f"\n🔄 REVERSE CHECK: NAME → URN MAPPING:")
        
        name_urn_mapping = both_not_null.groupby(name_col)[urn_col].apply(list).to_dict()
        
        consistent_reverse = 0
        inconsistent_reverse = 0
        reverse_issues = []
        
        for name, urns in name_urn_mapping.items():
            unique_urns = list(set(urns))
            if len(unique_urns) == 1:
                consistent_reverse += 1
            else:
                inconsistent_reverse += 1
                reverse_issues.append({
                    'name': name,
                    'urns': unique_urns,
                    'count': len(urns)
                })
        
        print(f"   ✅ Consistent Name→URN mappings: {consistent_reverse:,}")
        print(f"   ❌ Inconsistent Name→URN mappings: {inconsistent_reverse:,}")
        
        if inconsistent_reverse > 0:
            print(f"\n🚨 REVERSE MAPPING ISSUES!")
            print(f"   • {inconsistent_reverse} company names map to multiple URNs")
            
            print(f"\n📊 Top Reverse Issues:")
            reverse_issues.sort(key=lambda x: x['count'], reverse=True)
            
            for i, issue in enumerate(reverse_issues[:5], 1):
                name = issue['name']
                urns = issue['urns']
                count = issue['count']
                
                print(f"\n   {i:2d}. 🏢 Company: \"{name}\" ({count} records)")
                print(f"       Multiple URNs Detected:")
                for j, urn in enumerate(urns, 1):
                    urn_count = both_not_null[both_not_null[name_col] == name][urn_col].value_counts().get(urn, 0)
                    company_id = urn.split(':')[-1] if ':' in urn else urn
                    print(f"          {j}. ID {company_id}: {urn} ({urn_count} times)")
        
        # Sample good mappings
        print(f"\n✅ SAMPLE CONSISTENT MAPPINGS:")
        consistent_samples = []
        for urn, names in list(urn_name_mapping.items())[:10]:
            unique_names = list(set(names))
            if len(unique_names) == 1:
                company_id = urn.split(':')[-1] if ':' in urn else urn
                consistent_samples.append((company_id, unique_names[0], len(names)))
        
        for i, (company_id, name, count) in enumerate(consistent_samples[:5], 1):
            print(f"   {i}. ID {company_id} → \"{name}\" ({count} job postings)")
        
        # Data quality metrics
        print(f"\n📈 DATA QUALITY METRICS:")
        total_urns = len(urn_name_mapping)
        consistency_rate = (consistent_mappings / total_urns) * 100 if total_urns > 0 else 0
        
        print(f"   • URN→Name Consistency Rate: {consistency_rate:.1f}%")
        
        total_names = len(name_urn_mapping)
        reverse_consistency_rate = (consistent_reverse / total_names) * 100 if total_names > 0 else 0
        print(f"   • Name→URN Consistency Rate: {reverse_consistency_rate:.1f}%")
        
        if consistency_rate >= 95 and reverse_consistency_rate >= 95:
            print(f"   🎯 EXCELLENT data quality!")
        elif consistency_rate >= 80 and reverse_consistency_rate >= 80:
            print(f"   ⚠️  GOOD data quality with some issues")
        else:
            print(f"   ❌ POOR data quality - significant inconsistencies")
    
    # Overall data integrity assessment
    print(f"\n" + "="*60)
    print(f"🎯 OVERALL DATA INTEGRITY ASSESSMENT")
    print("="*60)
    
    # Check if there are any fundamental data issues
    df_analysis = df[[urn_col] + company_cols].dropna()
    
    if len(df_analysis) > 0:
        print(f"📊 Records with complete company data: {len(df_analysis):,}")
        
        # Check for obvious duplicates (same URN, same names)
        exact_duplicates = df_analysis.duplicated().sum()
        print(f"   • Exact duplicate rows: {exact_duplicates:,}")
        
        # Check for partial duplicates (same URN, different other fields)
        urn_duplicates = df_analysis[urn_col].duplicated().sum()
        print(f"   • URN duplicates (normal for multiple job postings): {urn_duplicates:,}")
        
        print(f"\n💡 INTERPRETATION:")
        if inconsistent_mappings == 0 and inconsistent_reverse == 0:
            print(f"   ✅ Perfect data consistency - No issues detected")
        else:
            print(f"   ⚠️  Data consistency issues found:")
            print(f"      • Same URN with different company names")
            print(f"      • Same company name with different URNs")
            print(f"      • Possible data collection/processing errors")
            print(f"      • May indicate company mergers, name changes, or data quality issues")
    
    return df

if __name__ == "__main__":
    result = cross_check_company_urn_names() 