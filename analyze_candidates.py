import pandas as pd

df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')

candidates = ['companyName', 'formattedLocation', 'employmentStatus', 'contentSource']

print('🎯 UNPROCESSED COLUMN CANDIDATES:')
print('='*50)

for col in candidates:
    print(f'\n📊 {col.upper()}:')
    print(f'• Data availability: {(df[col].notna().sum() / len(df) * 100):.1f}%')
    print(f'• Unique values: {df[col].nunique():,}')
    print(f'• Memory usage: {df[col].memory_usage(deep=True) / 1024**2:.2f} MB')
    print(f'• Data type: {df[col].dtype}')
    print(f'• Sample values: {list(df[col].dropna().unique()[:3])}')
    
    # Business potential assessment
    if col == 'companyName':
        print('🎯 Business Potential: HIGH - Company analysis, employer insights')
    elif col == 'formattedLocation':
        print('🎯 Business Potential: HIGH - Geographic analysis, location insights')  
    elif col == 'employmentStatus':
        print('🎯 Business Potential: MEDIUM - Job type analysis, employment patterns')
    elif col == 'contentSource':
        print('🎯 Business Potential: LOW - Technical metadata, limited business value') 