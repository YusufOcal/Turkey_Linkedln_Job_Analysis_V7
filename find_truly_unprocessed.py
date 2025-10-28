import pandas as pd

df = pd.read_csv('linkedin_jobs_dataset_title_quality_checked.csv')

print('🔍 FINDING TRULY UNPROCESSED COLUMNS BASED ON .MD DOCUMENTATION')
print('='*70)

# Comprehensive list of processed columns from .md documentation
processed_columns = {
    # Numeric optimizations
    'applies', 'views', 'company/employeeCount', 'company/followingState/followerCount', 'posterId',
    
    # Boolean optimizations  
    'easyApply', 'workRemoteAllowed', 'isPromoted', 'isReposted', 'salaryInsights/insightExists',
    'salary_capped', 'salary_within_range',
    
    # Deleted columns (won't appear but documented)
    'applyingInfo/closed', 'formattedEmploymentStatus', 'salaryInsights/compensationSource',
    'company/description', 'descriptionText',
    
    # Consolidated columns (source columns processed)
    'skills/0', 'skills/1', 'skills/2', 'skills/3', 'skills/4', 'skills/5', 'skills/6', 
    'skills/7', 'skills/8', 'skills/9', 'skills/10', 'skills/11', 'skills/12', 'skills/13',
    'benefits/0', 'benefits/1',
    
    # Feature engineered columns
    'title',
    
    # All derived/generated columns (patterns)
}

# Pattern-based processed identification
processed_patterns = [
    'consolidated', '_category', '_type', '_score', '_length', 
    'merged_', 'desc_', 'company_desc', 'title_', 'salary_'
]

# Find truly unprocessed columns
truly_unprocessed = []
processed_by_pattern = []

print('📋 COLUMN CLASSIFICATION:')
print('-'*50)

for col in df.columns:
    # Check if explicitly processed
    if col in processed_columns:
        continue
        
    # Check if matches processed patterns
    if any(pattern in col.lower() for pattern in processed_patterns):
        processed_by_pattern.append(col)
        continue
        
    # Check data quality
    non_null_pct = (df[col].notna().sum() / len(df)) * 100
    unique_count = df[col].nunique()
    
    # Must have good data quality to be a candidate
    if non_null_pct >= 75 and unique_count >= 3:
        truly_unprocessed.append((col, non_null_pct, unique_count))

# Sort by data quality
truly_unprocessed.sort(key=lambda x: x[1], reverse=True)

print('✅ TRULY UNPROCESSED ORIGINAL LINKEDIN COLUMNS:')
print('-'*50)

for i, (col, non_null_pct, unique_count) in enumerate(truly_unprocessed[:10], 1):
    print(f'{i:2d}. {col}')
    print(f'    📊 Data availability: {non_null_pct:.1f}%')
    print(f'    🔢 Unique values: {unique_count:,}')
    
    # Show sample data
    sample = df[col].dropna().head(2).tolist()
    sample_str = ', '.join([str(val)[:35] + '...' if len(str(val)) > 35 else str(val) for val in sample])
    print(f'    💡 Sample: {sample_str}')
    print()

print('🚫 PROCESSED COLUMNS (FROM .MD DOCS):')
print('-'*50)
explicitly_processed = [col for col in processed_columns if col in df.columns]
for col in explicitly_processed[:8]:
    print(f'• {col}')
if len(explicitly_processed) > 8:
    print(f'... and {len(explicitly_processed)-8} more explicitly processed')

print(f'\n🔧 PATTERN-BASED PROCESSED COLUMNS:')
print('-'*50)
for col in processed_by_pattern[:5]:
    print(f'• {col}')
if len(processed_by_pattern) > 5:
    print(f'... and {len(processed_by_pattern)-5} more pattern-processed')

if truly_unprocessed:
    best_candidate = truly_unprocessed[0]
    print(f'\n🎯 RECOMMENDED TRULY UNPROCESSED COLUMN: {best_candidate[0]}')
    print(f'✅ Verified unprocessed from .md documentation')
    print(f'📊 Data quality: {best_candidate[1]:.1f}% | Unique: {best_candidate[2]:,}')
    
    # Show more details about the recommended column
    col_name = best_candidate[0]
    print(f'\n📋 COLUMN ANALYSIS: {col_name}')
    print(f'• Data type: {df[col_name].dtype}')
    print(f'• Null count: {df[col_name].isnull().sum():,}')
    print(f'• Memory usage: {df[col_name].memory_usage(deep=True) / 1024 / 1024:.2f} MB')
    
    # Sample values
    print(f'• Sample values:')
    samples = df[col_name].dropna().head(5).tolist()
    for i, sample in enumerate(samples, 1):
        print(f'  {i}. {sample}')
        
else:
    print('\n⚠️ No suitable unprocessed candidates found')

print(f'\n📈 SUMMARY:')
print(f'• Total columns in dataset: {len(df.columns)}')
print(f'• Explicitly processed: {len([col for col in processed_columns if col in df.columns])}')
print(f'• Pattern-based processed: {len(processed_by_pattern)}')
print(f'• Truly unprocessed candidates: {len(truly_unprocessed)}')
print('='*70) 