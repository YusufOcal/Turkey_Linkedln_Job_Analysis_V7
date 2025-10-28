import pandas as pd
import numpy as np
import re

# Dataset oku
df = pd.read_csv('linkedin_jobs_dataset_title_quality_checked.csv')

print('='*80)
print('COMPREHENSIVE ANALYSIS: applyMethod COLUMN')
print('='*80)

# =============================================================================
# 1. SÜTUNUN NEYİ TEMSİL ETTİĞİ
# =============================================================================
print('\n🎯 1. COLUMN REPRESENTATION ANALYSIS')
print('-'*60)

print('📋 WHAT DOES applyMethod REPRESENT:')
print('• PURPOSE: LinkedIn iş başvuru metodolojisi')
print('• BUSINESS LOGIC: Kullanıcıların nasıl başvuracağını belirler')
print('• USER EXPERIENCE: Başvuru karmaşıklığı ve süreç tipi')
print('• EMPLOYER SETTING: İşverenin tercih ettiği başvuru yöntemi')

# Basic info
print(f'\n📊 BASIC STATISTICS:')
print(f'• Total records: {len(df):,}')
print(f'• Non-null count: {df["applyMethod"].notna().sum():,}')
print(f'• Null count: {df["applyMethod"].isnull().sum():,}')
print(f'• Data type: {df["applyMethod"].dtype}')
print(f'• Memory usage: {df["applyMethod"].memory_usage(deep=True) / 1024:.2f} KB')

# =============================================================================
# 2. VERİ TUTARSIZLIĞI TESPİTİ (DİĞER SÜTUNLARLA KARŞILAŞTIRMA)
# =============================================================================
print('\n\n🔍 2. DATA CONSISTENCY & CROSS-COLUMN VALIDATION')
print('-'*60)

# applyMethod değerlerini analiz et
apply_methods = df['applyMethod'].value_counts()
print('📊 APPLY METHOD DISTRIBUTION:')
for method, count in apply_methods.items():
    percentage = count / len(df) * 100
    print(f'• {method}: {count:,} ({percentage:.1f}%)')

# easyApply ile tutarlılık kontrolü
print(f'\n🔗 CONSISTENCY CHECK: applyMethod vs easyApply')
if 'easyApply' in df.columns:
    cross_tab = pd.crosstab(df['applyMethod'], df['easyApply'], margins=True)
    print('Cross-tabulation:')
    print(cross_tab)
    
    # Logic check
    print(f'\n⚠️ LOGIC VALIDATION:')
    # ComplexOnsiteApply genelde easyApply=False olmalı
    complex_easy = df[(df['applyMethod'] == 'ComplexOnsiteApply') & (df['easyApply'] == True)]
    print(f'• ComplexOnsiteApply + easyApply=True: {len(complex_easy)} ({len(complex_easy)/len(df)*100:.1f}%)')
    
    # OffsiteApply çeşitli easyApply değerleri alabilir
    offsite_easy = df[(df['applyMethod'] == 'OffsiteApply') & (df['easyApply'] == True)]
    offsite_hard = df[(df['applyMethod'] == 'OffsiteApply') & (df['easyApply'] == False)]
    print(f'• OffsiteApply + easyApply=True: {len(offsite_easy)} ({len(offsite_easy)/len(df)*100:.1f}%)')
    print(f'• OffsiteApply + easyApply=False: {len(offsite_hard)} ({len(offsite_hard)/len(df)*100:.1f}%)')
    
    if len(complex_easy) > 100:
        print('🚨 POTENTIAL INCONSISTENCY: ComplexOnsiteApply genelde easy olmamamalı!')

# applyUrl ile tutarlılık
print(f'\n🔗 CONSISTENCY CHECK: applyMethod vs applyUrl')
if 'applyUrl' in df.columns:
    # URL varlığı kontrolü
    has_url = df['applyUrl'].notna()
    no_url = df['applyUrl'].isna()
    
    print(f'• Records with applyUrl: {has_url.sum():,} ({has_url.sum()/len(df)*100:.1f}%)')
    print(f'• Records without applyUrl: {no_url.sum():,} ({no_url.sum()/len(df)*100:.1f}%)')
    
    # Method vs URL availability
    for method in apply_methods.index:
        method_records = df[df['applyMethod'] == method]
        with_url = method_records['applyUrl'].notna().sum()
        without_url = method_records['applyUrl'].isna().sum()
        print(f'• {method}: URL var={with_url}, URL yok={without_url}')

# =============================================================================
# 3. VERİ TİPİ UYUMLULUĞU
# =============================================================================
print('\n\n📋 3. DATA TYPE COMPATIBILITY CHECK')
print('-'*60)

print(f'📊 CURRENT DATA TYPE ANALYSIS:')
print(f'• Current dtype: {df["applyMethod"].dtype}')
print(f'• Expected dtype: object/string (categorical data)')

# Veri içeriği kontrolü
unique_values = df['applyMethod'].unique()
print(f'• Unique values count: {len(unique_values)}')
print(f'• Unique values: {list(unique_values)}')

# Uyumsuzluk kontrolü
print(f'\n🔍 DATA TYPE CONSISTENCY CHECK:')
all_strings = all(isinstance(val, str) or pd.isna(val) for val in df['applyMethod'])
print(f'• All values are strings: {all_strings}')

if all_strings:
    print('✅ DATA TYPE: Perfect compatibility - all values are strings')
else:
    print('❌ DATA TYPE: Issues detected - non-string values found')
    non_strings = df[~df['applyMethod'].apply(lambda x: isinstance(x, str) or pd.isna(x))]
    print(f'• Non-string records: {len(non_strings)}')

# Kategorik optimizasyon önerisi
print(f'\n💡 OPTIMIZATION RECOMMENDATION:')
print(f'• Current: object dtype ({df["applyMethod"].memory_usage(deep=True) / 1024:.2f} KB)')
print(f'• Recommended: category dtype (memory savings possible)')

# =============================================================================
# 4. BOŞ ALAN YOĞUNLUĞU TESPİTİ
# =============================================================================
print('\n\n📊 4. NULL DENSITY ANALYSIS')
print('-'*60)

null_count = df['applyMethod'].isnull().sum()
null_percentage = null_count / len(df) * 100

print(f'📈 NULL STATISTICS:')
print(f'• Null count: {null_count:,}')
print(f'• Null percentage: {null_percentage:.2f}%')
print(f'• Non-null count: {df["applyMethod"].notna().sum():,}')

if null_count > 0:
    print(f'\n🔧 NULL FILLING STRATEGIES:')
    print(f'• Strategy 1: Most frequent value imputation')
    most_frequent = df['applyMethod'].mode()[0] if len(df['applyMethod'].mode()) > 0 else 'Unknown'
    print(f'  - Fill with: "{most_frequent}"')
    
    print(f'• Strategy 2: Business logic-based filling')
    print(f'  - easyApply=True → "OffsiteApply"')
    print(f'  - easyApply=False → "ComplexOnsiteApply"') 
    
    print(f'• Strategy 3: Default category')
    print(f'  - Fill with: "Unknown" or "NotSpecified"')
else:
    print('✅ EXCELLENT: No null values detected')

# =============================================================================
# 5. VERİ TİPİ OPTİMİZASYONU
# =============================================================================
print('\n\n🔧 5. DATA TYPE OPTIMIZATION')
print('-'*60)

print(f'📊 MEMORY ANALYSIS:')
current_memory = df['applyMethod'].memory_usage(deep=True)
print(f'• Current memory (object): {current_memory / 1024:.2f} KB')

# Category dönüşümünü test et
try:
    df_test = df.copy()
    df_test['applyMethod_cat'] = df_test['applyMethod'].astype('category')
    cat_memory = df_test['applyMethod_cat'].memory_usage(deep=True)
    memory_savings = current_memory - cat_memory
    savings_percentage = memory_savings / current_memory * 100
    
    print(f'• Optimized memory (category): {cat_memory / 1024:.2f} KB')
    print(f'• Memory savings: {memory_savings / 1024:.2f} KB ({savings_percentage:.1f}%)')
    
    if savings_percentage > 10:
        print('✅ RECOMMENDATION: Convert to category dtype')
    else:
        print('ℹ️ RECOMMENDATION: Keep current object dtype')
        
except Exception as e:
    print(f'❌ Category conversion test failed: {e}')

# =============================================================================
# 6. FORMAT STANDARDIZASYONU (CASE, KARAKTER FARKLILIKLARI)
# =============================================================================
print('\n\n🔤 6. FORMAT STANDARDIZATION ANALYSIS')
print('-'*60)

print(f'📋 CASE SENSITIVITY CHECK:')
values_lower = df['applyMethod'].str.lower().value_counts()
values_original = df['applyMethod'].value_counts()

print(f'Original case distribution:')
for val, count in values_original.items():
    print(f'• "{val}": {count:,}')

print(f'\nLowercase distribution:')
for val, count in values_lower.items():
    print(f'• "{val}": {count:,}')

# Case karışıklığı kontrolü
case_issues = len(values_original) != len(values_lower)
print(f'\n🔍 CASE CONSISTENCY:')
print(f'• Case variations detected: {case_issues}')

if case_issues:
    print('❌ CASE ISSUES: Multiple case variations found')
    print('🔧 RECOMMENDATION: Standardize to consistent case')
else:
    print('✅ CASE PERFECT: No case variations')

# Karakter kontrolü (Türkçe karakterler)
print(f'\n🔤 CHARACTER ANALYSIS:')
has_turkish_chars = df['applyMethod'].str.contains('[çğıöşüÇĞIİÖŞÜ]', na=False).any()
has_special_chars = df['applyMethod'].str.contains('[^a-zA-Z0-9\s]', na=False).any()

print(f'• Contains Turkish characters: {has_turkish_chars}')
print(f'• Contains special characters: {has_special_chars}')

# Whitespace kontrolü
has_leading_space = df['applyMethod'].str.startswith(' ', na=False).any()
has_trailing_space = df['applyMethod'].str.endswith(' ', na=False).any()
has_multiple_spaces = df['applyMethod'].str.contains('  +', na=False).any()

print(f'• Leading spaces: {has_leading_space}')
print(f'• Trailing spaces: {has_trailing_space}')
print(f'• Multiple spaces: {has_multiple_spaces}')

if has_leading_space or has_trailing_space or has_multiple_spaces:
    print('🔧 RECOMMENDATION: Apply .strip() and space normalization')

# =============================================================================
# 7. ÇOĞULLAŞMIŞ SÜTUN ANALİZİ
# =============================================================================
print('\n\n🔍 7. MULTIPLE COLUMN PATTERN ANALYSIS')
print('-'*60)

# apply ile başlayan sütunları bul
apply_related_columns = [col for col in df.columns if 'apply' in col.lower()]
print(f'📋 APPLY-RELATED COLUMNS FOUND: {len(apply_related_columns)}')

for i, col in enumerate(apply_related_columns, 1):
    non_null_count = df[col].notna().sum()
    unique_count = df[col].nunique()
    print(f'{i:2d}. {col}')
    print(f'    • Non-null: {non_null_count:,} ({non_null_count/len(df)*100:.1f}%)')
    print(f'    • Unique values: {unique_count:,}')

print(f'\n🔍 MULTIPLIED COLUMN STRATEGY:')
if len(apply_related_columns) > 1:
    print('• Multiple apply-related columns detected')
    print('• Primary: applyMethod (application method type)')
    print('• Secondary: applyUrl (application URL)')
    print('• Strategy: Analyze relationship patterns')
    print('• Consideration: Create consolidated application insights')
else:
    print('• Single apply-related column (applyMethod only)')
    print('• No consolidation needed')

# =============================================================================
# 8. DİĞER SÜTUNLARLA BENZERLİK ANALİZİ
# =============================================================================
print('\n\n🔗 8. SIMILARITY WITH OTHER COLUMNS')
print('-'*60)

def jaccard_similarity(set1, set2):
    if len(set1) == 0 and len(set2) == 0:
        return 1.0
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union if union > 0 else 0

print(f'📊 SIMILARITY ANALYSIS:')

# Categorical sütunları bul
categorical_columns = []
for col in df.columns:
    if col != 'applyMethod' and df[col].dtype == 'object':
        unique_ratio = df[col].nunique() / len(df)
        if unique_ratio < 0.1:  # Kategorik olabilir
            categorical_columns.append(col)

apply_method_set = set(df['applyMethod'].dropna().astype(str))

print(f'Checking similarity with categorical columns:')
for col in categorical_columns[:10]:  # İlk 10'u kontrol et
    col_set = set(df[col].dropna().astype(str))
    similarity = jaccard_similarity(apply_method_set, col_set)
    
    print(f'• applyMethod vs {col}: {similarity:.3f} similarity')
    
    if similarity > 0.8:
        print(f'  🚨 HIGH SIMILARITY - Consider consolidation or deletion')
    elif similarity > 0.5:
        print(f'  ⚠️ MODERATE SIMILARITY - Review relationship')
    elif similarity > 0.1:
        print(f'  📋 LOW SIMILARITY - Independent content')
    else:
        print(f'  ✅ NO SIMILARITY - Completely independent')

# Exact duplicate kontrolü
print(f'\n🔍 EXACT DUPLICATE CHECK:')
duplicate_found = False
for col in df.columns:
    if col != 'applyMethod' and df[col].dtype == 'object':
        if df['applyMethod'].equals(df[col]):
            print(f'🚨 EXACT DUPLICATE FOUND: {col}')
            duplicate_found = True

if not duplicate_found:
    print('✅ NO EXACT DUPLICATES: applyMethod is unique')

# =============================================================================
# 9. EK ÖNERİLER VE BULGULAR
# =============================================================================
print('\n\n💡 9. ADDITIONAL INSIGHTS & RECOMMENDATIONS')
print('-'*60)

print('🎯 CRITICAL FINDINGS:')

# Business logic tutarlılığı
if 'easyApply' in df.columns:
    complex_easy_count = len(df[(df['applyMethod'] == 'ComplexOnsiteApply') & (df['easyApply'] == True)])
    if complex_easy_count > 50:
        print(f'🚨 BUSINESS LOGIC ISSUE: {complex_easy_count} ComplexOnsiteApply jobs marked as easyApply=True')
        print('   → This contradicts expected behavior')
        print('   → Recommendation: Data validation and correction needed')

# Null analizi
if df['applyMethod'].isnull().sum() == 0:
    print('✅ DATA QUALITY: Perfect completeness - no nulls')
else:
    print(f'⚠️ DATA QUALITY: {df["applyMethod"].isnull().sum()} null values need attention')

# Kategorik optimizasyon
unique_count = df['applyMethod'].nunique()
if unique_count <= 10:
    print(f'✅ OPTIMIZATION: Perfect categorical data ({unique_count} categories)')
    print('   → Convert to category dtype for memory efficiency')

# İş analizi potansiyeli
print(f'\n🚀 BUSINESS INTELLIGENCE POTENTIAL:')
print(f'• Application funnel analysis capability')
print(f'• User experience impact measurement')
print(f'• Employer preference trending')
print(f'• Conversion rate optimization insights')

print('\n' + '='*80)
print('COMPREHENSIVE ANALYSIS COMPLETED - applyMethod COLUMN')
print('='*80) 