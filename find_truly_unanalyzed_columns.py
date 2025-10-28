import pandas as pd
import numpy as np

def find_truly_unanalyzed_columns():
    """Gerçekten analiz edilmemiş LinkedIn sütunlarını bul (güncel liste ile)"""
    
    print("🔍 GERÇEKTEN ANALİZ EDİLMEMİŞ SÜTUNLAR TESPİTİ")
    print("="*65)
    
    # Current dataset
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    # UPDATED analyzed columns list (including views and other analyzed ones)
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
        
        # Previously analyzed columns
        'title': 'Processed in earlier phases',
        'views': 'User analyzed previously',
        'id': 'Likely metadata/identifier',
        'link': 'Likely metadata/URL',
        'jobApplicantInsights/entityUrn': 'Likely metadata/URN',
        
        # Description analysis columns (if analyzed before)
        'desc_length': 'Description analysis artifact',
        'desc_sections_count': 'Description analysis artifact',  
        'desc_language_type': 'Description analysis artifact',
        'desc_quality_score': 'Description analysis artifact',
        
        # Time/date columns (likely analyzed)
        'merged_postedDateTime': 'Date/time column',
        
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
    
    print(f"\n📊 GÜNCEL ANALİZ EDİLMİŞ SÜTUNLAR ({len(analyzed_columns)}):")
    for col, status in analyzed_columns.items():
        exists = "✅" if col in df.columns else "❌"
        print(f"   {exists} {col}: {status}")
    
    # All current columns
    current_columns = list(df.columns)
    
    # Identify TRULY unanalyzed columns
    truly_unanalyzed = [col for col in current_columns if col not in analyzed_columns.keys()]
    
    print(f"\n🔍 GERÇEKTEN ANALİZ EDİLMEMİŞ SÜTUNLAR ({len(truly_unanalyzed)}):")
    print("-"*50)
    
    if not truly_unanalyzed:
        print("🎉 TÜM SÜTUNLAR ANALİZ EDİLMİŞ!")
        return [], []
    
    # Detailed analysis of truly unanalyzed columns
    detailed_analysis = []
    
    for col in truly_unanalyzed:
        # Comprehensive analysis
        null_count = df[col].isnull().sum()
        null_pct = (null_count / len(df)) * 100
        unique_count = df[col].nunique()
        data_type = df[col].dtype
        memory_mb = df[col].memory_usage(deep=True) / 1024**2
        
        # Value analysis
        if data_type in ['object']:
            # String analysis
            sample_values = df[col].dropna().head(5).tolist()
            avg_length = df[col].dropna().astype(str).str.len().mean() if len(df[col].dropna()) > 0 else 0
            max_length = df[col].dropna().astype(str).str.len().max() if len(df[col].dropna()) > 0 else 0
            
            analysis_data = {
                'column': col,
                'type': data_type,
                'null_pct': null_pct,
                'unique_count': unique_count,
                'memory_mb': memory_mb,
                'avg_length': avg_length,
                'max_length': max_length,
                'samples': sample_values
            }
        else:
            # Numeric analysis
            try:
                min_val = df[col].min()
                max_val = df[col].max()
                mean_val = df[col].mean()
                median_val = df[col].median()
                
                analysis_data = {
                    'column': col,
                    'type': data_type,
                    'null_pct': null_pct,
                    'unique_count': unique_count,
                    'memory_mb': memory_mb,
                    'min_val': min_val,
                    'max_val': max_val,
                    'mean_val': mean_val,
                    'median_val': median_val
                }
            except:
                analysis_data = {
                    'column': col,
                    'type': data_type,
                    'null_pct': null_pct,
                    'unique_count': unique_count,
                    'memory_mb': memory_mb
                }
        
        detailed_analysis.append(analysis_data)
    
    # Display detailed analysis
    for i, analysis in enumerate(detailed_analysis, 1):
        col = analysis['column']
        print(f"\n{i:2d}. 📊 {col}")
        print(f"    🔧 Type: {analysis['type']} | Memory: {analysis['memory_mb']:.2f} MB")
        print(f"    🕳️  Null: {analysis['null_pct']:.1f}% | Unique: {analysis['unique_count']:,}")
        
        # Type-specific details
        if analysis['type'] == 'object':
            if 'avg_length' in analysis:
                print(f"    📝 Avg Length: {analysis['avg_length']:.1f} | Max Length: {analysis['max_length']}")
            if 'samples' in analysis and analysis['samples']:
                sample_str = ', '.join([str(v)[:40] + '...' if len(str(v)) > 40 else str(v) for v in analysis['samples'][:3]])
                print(f"    🔍 Samples: {sample_str}")
        else:
            if 'min_val' in analysis:
                print(f"    📈 Range: {analysis['min_val']} - {analysis['max_val']}")
                print(f"    📊 Mean: {analysis['mean_val']:.2f} | Median: {analysis['median_val']:.2f}")
        
        # Business value assessment
        col_lower = col.lower()
        if any(keyword in col_lower for keyword in ['salary', 'compensation', 'pay']):
            print(f"    💰 Business Value: SALARY - Critical for market analysis")
        elif any(keyword in col_lower for keyword in ['company', 'employer']):
            print(f"    🏢 Business Value: COMPANY - Employer insights")
        elif any(keyword in col_lower for keyword in ['skill', 'requirement']):
            print(f"    🎯 Business Value: SKILLS - Job requirement analysis")
        elif any(keyword in col_lower for keyword in ['experience', 'level']):
            print(f"    📈 Business Value: EXPERIENCE - Seniority analysis")
        elif any(keyword in col_lower for keyword in ['industry', 'sector']):
            print(f"    🏭 Business Value: INDUSTRY - Sector analysis")
        else:
            print(f"    ❓ Business Value: To be determined")
    
    # Priority recommendations
    print(f"\n💡 ÖNCELİK ÖNERİLERİ:")
    print("="*40)
    
    # Sort by priority criteria
    priority_scores = []
    for analysis in detailed_analysis:
        score = 0
        
        # Completeness score (less nulls = higher score)
        if analysis['null_pct'] < 5:
            score += 30
        elif analysis['null_pct'] < 20:
            score += 20
        elif analysis['null_pct'] < 50:
            score += 10
        
        # Variety score (more unique values = higher score, but not too many)
        if 10 <= analysis['unique_count'] <= 1000:
            score += 25
        elif 1000 < analysis['unique_count'] <= 5000:
            score += 15
        elif analysis['unique_count'] > 1:
            score += 10
        
        # Business value score
        col_lower = analysis['column'].lower()
        if any(keyword in col_lower for keyword in ['salary', 'compensation']):
            score += 40
        elif any(keyword in col_lower for keyword in ['company', 'industry']):
            score += 30
        elif any(keyword in col_lower for keyword in ['skill', 'experience']):
            score += 25
        else:
            score += 10
        
        # Memory efficiency (smaller = better for analysis)
        if analysis['memory_mb'] < 1:
            score += 10
        elif analysis['memory_mb'] < 5:
            score += 5
        
        priority_scores.append((analysis['column'], score, analysis))
    
    # Sort by score descending
    priority_scores.sort(key=lambda x: x[1], reverse=True)
    
    if priority_scores:
        print(f"🏆 TOP 3 ÖNERİ:")
        for i, (col, score, analysis) in enumerate(priority_scores[:3], 1):
            print(f"   {i}. {col} (Score: {score})")
            print(f"      📊 Completeness: {100-analysis['null_pct']:.1f}%")
            print(f"      🔢 Unique values: {analysis['unique_count']:,}")
            print(f"      💾 Memory: {analysis['memory_mb']:.2f} MB")
            
            # Why this recommendation
            reasons = []
            if analysis['null_pct'] < 5:
                reasons.append("Yüksek completeness")
            if 10 <= analysis['unique_count'] <= 1000:
                reasons.append("İdeal unique value range")
            
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['salary', 'compensation']):
                reasons.append("Kritik salary bilgisi")
            elif any(keyword in col_lower for keyword in ['company', 'industry']):
                reasons.append("Önemli company/industry bilgisi")
            
            if reasons:
                print(f"      ✅ Nedenler: {', '.join(reasons)}")
            print()
        
        top_col = priority_scores[0][0]
        print(f"🚀 EN ÖNERİLEN ANALİZ SÜTUNU: {top_col}")
        print(f"   Bu sütun için 8-Phase comprehensive analysis başlatılabilir!")
    
    return truly_unanalyzed, priority_scores

if __name__ == "__main__":
    unanalyzed, priorities = find_truly_unanalyzed_columns() 