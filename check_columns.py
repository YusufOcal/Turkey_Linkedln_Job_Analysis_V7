import pandas as pd

# Dataset oku
df = pd.read_csv('linkedin_jobs_dataset_title_quality_checked.csv')

print('='*80)
print('DATASET COLUMNS OVERVIEW')
print('='*80)

print(f'📊 Dataset Info:')
print(f'• Total records: {len(df):,}')
print(f'• Total columns: {len(df.columns)}')

print(f'\n📋 ALL COLUMNS:')
print('-'*50)

for i, col in enumerate(df.columns, 1):
    # Check basic stats
    non_null_count = df[col].notna().sum()
    null_percentage = (df[col].isna().sum() / len(df)) * 100
    unique_count = df[col].nunique()
    
    print(f'{i:2d}. {col}')
    print(f'    📊 Non-null: {non_null_count:,} ({100-null_percentage:.1f}%)')
    print(f'    🔢 Unique values: {unique_count:,}')
    
    # Show sample values
    sample_values = df[col].dropna().head(2).tolist()
    sample_str = ', '.join([str(val)[:30] + '...' if len(str(val)) > 30 else str(val) for val in sample_values])
    print(f'    💡 Sample: {sample_str}')
    print()

print('='*80)
print('COLUMN SELECTION CANDIDATES')
print('='*80)

# Processed columns (skip these)
processed_columns = ['title', 'title_seniority', 'title_skills_category', 'title_language']

print('🚫 ALREADY PROCESSED:')
for col in processed_columns:
    if col in df.columns:
        print(f'• {col}')

print('\n✅ CANDIDATES FOR NEXT ANALYSIS:')
candidates = []
for col in df.columns:
    if col not in processed_columns:
        non_null_pct = (df[col].notna().sum() / len(df)) * 100
        unique_count = df[col].nunique()
        
        # Good candidates: high data availability, reasonable uniqueness
        if non_null_pct >= 70 and unique_count >= 10:
            candidates.append((col, non_null_pct, unique_count))

# Sort by data availability
candidates.sort(key=lambda x: x[1], reverse=True)

for i, (col, non_null_pct, unique_count) in enumerate(candidates[:10], 1):
    print(f'{i:2d}. {col}')
    print(f'    • Data availability: {non_null_pct:.1f}%')
    print(f'    • Unique values: {unique_count:,}')

if candidates:
    print(f'\n🎯 RECOMMENDED NEXT COLUMN: {candidates[0][0]}')
    print(f'• Excellent data quality: {candidates[0][1]:.1f}% non-null')
    print(f'• Rich content: {candidates[0][2]:,} unique values')
else:
    print('\n⚠️ No suitable candidates found')

print('\n' + '='*80) 