import pandas as pd

df = pd.read_csv('linkedin_jobs_dataset_title_quality_checked.csv')

print('🔍 FINDING TRULY UNPROCESSED COLUMNS')
print('='*60)

# Original LinkedIn columns (filter out processed/derived ones)
original_cols = []
processed_cols = []

for col in df.columns:
    # Processed/derived columns have these patterns
    if any(pattern in col.lower() for pattern in [
        'consolidated', '_category', '_type', '_score', '_length', 
        'merged_', 'desc_', 'company_desc', 'title_', 'salary_'
    ]):
        processed_cols.append(col)
    else:
        original_cols.append(col)

print(f'📊 ORIGINAL LINKEDIN COLUMNS ({len(original_cols)}):')
print('-'*40)

candidates = []
for col in original_cols:
    non_null_pct = (df[col].notna().sum() / len(df)) * 100
    unique_count = df[col].nunique()
    
    # Good candidates: high data availability, reasonable diversity
    if non_null_pct >= 80 and unique_count >= 5:
        candidates.append((col, non_null_pct, unique_count))

# Sort by data quality
candidates.sort(key=lambda x: x[1], reverse=True)

print('✅ TOP UNPROCESSED CANDIDATES:')
print('-'*40)

for i, (col, non_null_pct, unique_count) in enumerate(candidates[:8], 1):
    print(f'{i}. {col}')
    print(f'   📊 Data availability: {non_null_pct:.1f}%')
    print(f'   🔢 Unique values: {unique_count:,}')
    
    # Show sample data
    sample = df[col].dropna().head(2).tolist()
    sample_str = ', '.join([str(val)[:40] + '...' if len(str(val)) > 40 else str(val) for val in sample])
    print(f'   💡 Sample: {sample_str}')
    print()

if candidates:
    print(f'🎯 RECOMMENDED UNPROCESSED COLUMN: {candidates[0][0]}')
    print(f'✅ This is a raw LinkedIn field with excellent data quality')
    print(f'📊 Data: {candidates[0][1]:.1f}% complete | {candidates[0][2]:,} unique values')
else:
    print('⚠️ No suitable unprocessed candidates found')

print('\n🚫 PROCESSED COLUMNS (SKIP THESE):')
print('-'*40)
for col in processed_cols[:10]:  # Show first 10
    print(f'• {col}')
if len(processed_cols) > 10:
    print(f'... and {len(processed_cols)-10} more processed columns')

print(f'\n📈 SUMMARY:')
print(f'• Original columns: {len(original_cols)}')
print(f'• Processed columns: {len(processed_cols)}')
print(f'• Good candidates: {len(candidates)}')
print(f'• Total columns: {len(df.columns)}') 