import pandas as pd
import numpy as np

def find_unanalyzed_linkedin_columns():
    """Analiz edilmemiş orijinal LinkedIn sütunlarını bul"""
    
    print("🔍 ANALİZ EDİLMEMİŞ LİNKEDİN SÜTUNLARI TESPİTİ")
    print("="*65)
    
    # Current dataset
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # Analyzed columns so far (documented)
    analyzed_columns = {
        # Location columns (Phase 39)
        'formattedLocation': 'Processed & optimized',
        'company/Country': 'Created from extraction', 
        'company/City': 'Created from extraction',
        'salary/location': 'Kept as valuable',
        'company_desc_geographic_reach': 'Kept as valuable',
        
        # Workplace columns (Phase 40)
        'jobWorkplaceTypes/0/localizedName': 'Kept & optimized',
        'jobWorkplaceTypes/0/localizedDescription': 'Deleted (redundant)',
        
        # Title column (earlier phases)
        'title': 'Processed in earlier phases',
        
        # Deleted location columns
        'merged_locationName': 'Deleted (redundant)',
        'workplaceTypes/0': 'Deleted', 
        'location/countryISOCode': 'Deleted',
        'country': 'Deleted (redundant)',
        'jobWorkplaceTypes/0/entityUrn': 'Deleted',
        'jobWorkplaceTypes/0/workplaceTypeEnum': 'Deleted',
        'merged_locationUrn': 'Deleted',
        'company/companyAddress/addressCountry': 'Deleted',
        'company/companyAddress/addressLocality': 'Deleted',
        'company/companyAddress/addressRegion': 'Deleted',
        'company/companyAddress/postalCode': 'Deleted',
        'company/companyAddress/streetAddress': 'Deleted',
        'company/companyAddress/type': 'Deleted'
    }
    
    print(f"\n📊 ANALİZ EDİLMİŞ SÜTUNLAR ({len(analyzed_columns)}):")
    for col, status in analyzed_columns.items():
        exists = "✅" if col in df.columns else "❌"
        print(f"   {exists} {col}: {status}")
    
    # All current columns
    current_columns = list(df.columns)
    
    # Identify unanalyzed columns
    unanalyzed = [col for col in current_columns if col not in analyzed_columns.keys()]
    
    print(f"\n🔍 ANALİZ EDİLMEMİŞ SÜTUNLAR ({len(unanalyzed)}):")
    print("-"*50)
    
    # Categorize unanalyzed columns
    categories = {
        'salary': [],
        'company': [],
        'job_description': [],
        'skills': [], 
        'experience': [],
        'industry': [],
        'employment_type': [],
        'benefits': [],
        'metadata': [],
        'other': []
    }
    
    for col in unanalyzed:
        col_lower = col.lower()
        
        if any(keyword in col_lower for keyword in ['salary', 'compensation', 'pay']):
            categories['salary'].append(col)
        elif any(keyword in col_lower for keyword in ['company', 'employer', 'organization']):
            categories['company'].append(col)
        elif any(keyword in col_lower for keyword in ['description', 'summary', 'detail']):
            categories['job_description'].append(col)
        elif any(keyword in col_lower for keyword in ['skill', 'requirement', 'qualification']):
            categories['skills'].append(col)
        elif any(keyword in col_lower for keyword in ['experience', 'level', 'seniority']):
            categories['experience'].append(col)
        elif any(keyword in col_lower for keyword in ['industry', 'sector', 'field']):
            categories['industry'].append(col)
        elif any(keyword in col_lower for keyword in ['employment', 'job_type', 'contract']):
            categories['employment_type'].append(col)
        elif any(keyword in col_lower for keyword in ['benefit', 'perk', 'advantage']):
            categories['benefits'].append(col)
        elif any(keyword in col_lower for keyword in ['id', 'urn', 'url', 'link', 'timestamp']):
            categories['metadata'].append(col)
        else:
            categories['other'].append(col)
    
    # Display by category with basic analysis
    for category, columns in categories.items():
        if columns:
            print(f"\n📂 {category.upper()} COLUMNS ({len(columns)}):")
            
            for col in columns:
                # Basic analysis for each column
                null_count = df[col].isnull().sum()
                null_pct = (null_count / len(df)) * 100
                unique_count = df[col].nunique()
                data_type = df[col].dtype
                memory_mb = df[col].memory_usage(deep=True) / 1024**2
                
                # Sample values
                sample_values = df[col].dropna().head(3).tolist()
                sample_str = ', '.join([str(v)[:30] + '...' if len(str(v)) > 30 else str(v) for v in sample_values])
                
                print(f"   📝 {col}:")
                print(f"      • Type: {data_type} | Memory: {memory_mb:.2f} MB")
                print(f"      • Null: {null_count:,} ({null_pct:.1f}%) | Unique: {unique_count:,}")
                print(f"      • Samples: {sample_str}")
                print()
    
    # Prioritization recommendations
    print(f"💡 ANALİZ ÖNCELİK ÖNERİLERİ:")
    print("="*50)
    
    priority_suggestions = []
    
    # High completion rate columns
    for col in unanalyzed:
        null_pct = (df[col].isnull().sum() / len(df)) * 100
        unique_count = df[col].nunique()
        
        if null_pct < 10 and unique_count > 1:  # Good completion, has variety
            priority_suggestions.append((col, null_pct, unique_count, 'HIGH'))
        elif null_pct < 30 and unique_count > 5:  # Decent completion, good variety
            priority_suggestions.append((col, null_pct, unique_count, 'MEDIUM'))
        elif null_pct < 50:
            priority_suggestions.append((col, null_pct, unique_count, 'LOW'))
    
    # Sort by priority and completion
    priority_suggestions.sort(key=lambda x: (x[3] == 'HIGH', -x[1], x[2]), reverse=True)
    
    print(f"🔥 YÜKSEKÖNCELİKÖNERİLER:")
    high_priority = [s for s in priority_suggestions if s[3] == 'HIGH'][:5]
    
    for i, (col, null_pct, unique_count, priority) in enumerate(high_priority, 1):
        memory_mb = df[col].memory_usage(deep=True) / 1024**2
        print(f"   {i}. {col}")
        print(f"      📊 Completeness: {100-null_pct:.1f}% | Variety: {unique_count:,} unique")
        print(f"      💾 Memory: {memory_mb:.2f} MB | Type: {df[col].dtype}")
        
        # Quick assessment
        if 'salary' in col.lower():
            print(f"      🎯 Business Value: Salary analysis critical for market insights")
        elif 'company' in col.lower():
            print(f"      🎯 Business Value: Company data valuable for employer analysis")
        elif 'description' in col.lower():
            print(f"      🎯 Business Value: Job content analysis for skill/requirement trends")
        else:
            print(f"      🎯 Business Value: Potential analytics value")
        print()
    
    # Final recommendation
    if high_priority:
        top_recommendation = high_priority[0]
        print(f"🏆 TOP ÖNERİ ANALİZ SÜTUNU:")
        print(f"   📊 {top_recommendation[0]}")
        print(f"   ✅ Completeness: {100-top_recommendation[1]:.1f}%")
        print(f"   ✅ Unique values: {top_recommendation[2]:,}")
        print(f"   ✅ Analytics potential: HIGH")
        print(f"\n   🚀 Bu sütun için 8-Phase analysis başlatılabilir!")
    
    return unanalyzed, high_priority

if __name__ == "__main__":
    unanalyzed, priorities = find_unanalyzed_linkedin_columns() 