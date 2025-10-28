import pandas as pd
import numpy as np
from collections import Counter
import re
from difflib import SequenceMatcher

# Dataset'i oku
df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')

print('='*80)
print('TITLE COLUMN - 8-PHASE COMPREHENSIVE ANALYSIS')
print('='*80)

# =============================================================================
# PHASE 1: SÜTUNUN TEMSİL ETTİĞİ VERİ YAPISI ANALİZİ
# =============================================================================
print('\n🔍 PHASE 1: COLUMN REPRESENTATION ANALYSIS')
print('-'*50)

print('COLUMN PURPOSE:')
print('• "title" sütunu LinkedIn iş ilanlarındaki iş pozisyonu başlıklarını temsil eder')
print('• Bu sütun, iş arayanlara sunulan pozisyonun adını ve seviyesini içerir')
print('• İş başvuruları ve filtreleme için kritik öneme sahiptir')
print('• Business değeri: İş kategorisi, deneyim seviyesi, departman analizi')

print(f'\nBASIC METRICS:')
print(f'• Total records: {len(df):,}')
print(f'• Unique titles: {df["title"].nunique():,}')
print(f'• Null count: {df["title"].isnull().sum()}')
print(f'• Data type: {df["title"].dtype}')
print(f'• Memory usage: {df["title"].memory_usage(deep=True) / 1024**2:.2f} MB')

# =============================================================================
# PHASE 2: TUTARLILIK KONTROLÜ (DİĞER SÜTUNLARLA KARŞILAŞTIRMA)
# =============================================================================
print('\n\n🔍 PHASE 2: CONSISTENCY CHECK WITH OTHER COLUMNS')
print('-'*50)

# standardizedTitle ile karşılaştırma
if 'standardizedTitle' in df.columns:
    print('COMPARISON WITH standardizedTitle:')
    title_vs_standard = df[['title', 'standardizedTitle']].dropna()
    
    if len(title_vs_standard) > 0:
        # Aynı olan kayıtlar
        same_count = (title_vs_standard['title'] == title_vs_standard['standardizedTitle']).sum()
        print(f'• Identical records: {same_count:,} ({same_count/len(title_vs_standard)*100:.1f}%)')
        print(f'• Different records: {len(title_vs_standard)-same_count:,} ({(len(title_vs_standard)-same_count)/len(title_vs_standard)*100:.1f}%)')
        
        # Farklı olanları örnekle
        different_mask = title_vs_standard['title'] != title_vs_standard['standardizedTitle']
        if different_mask.sum() > 0:
            print('\nDIFFERENCE EXAMPLES:')
            sample_diff = title_vs_standard[different_mask].head(10)
            for i, (idx, row) in enumerate(sample_diff.iterrows(), 1):
                print(f'{i:2d}. title: "{row["title"]}"')
                print(f'    standard: "{row["standardizedTitle"]}"')

# formattedExperienceLevel ile logical consistency check
if 'formattedExperienceLevel' in df.columns:
    print('\nLOGICAL CONSISTENCY WITH formattedExperienceLevel:')
    experience_df = df[['title', 'formattedExperienceLevel']].dropna()
    
    # Senior title'larda experience level kontrolü
    senior_titles = experience_df[experience_df['title'].str.contains('Senior|Sr\.|Lead|Principal', case=False, na=False)]
    if len(senior_titles) > 0:
        senior_exp_dist = senior_titles['formattedExperienceLevel'].value_counts()
        print(f'• Senior titles count: {len(senior_titles)}')
        print('• Experience level distribution in senior titles:')
        for exp, count in senior_exp_dist.items():
            print(f'  - {exp}: {count} ({count/len(senior_titles)*100:.1f}%)')

# =============================================================================
# PHASE 3: VERİ TİPİ UYUMU KONTROLÜ
# =============================================================================
print('\n\n🔍 PHASE 3: DATA TYPE COMPATIBILITY CHECK')
print('-'*50)

print(f'CURRENT DATA TYPE: {df["title"].dtype}')
print('EXPECTED DATA TYPE: object/string ✅')

# Numeric olmayan karakterlerin kontrolü
numeric_pattern = re.compile(r'^\d+$')
numeric_titles = df['title'].apply(lambda x: bool(numeric_pattern.match(str(x))) if pd.notna(x) else False)
numeric_count = numeric_titles.sum()

print(f'\nDATA TYPE VALIDATION:')
print(f'• Pure numeric titles: {numeric_count} ({numeric_count/len(df)*100:.3f}%)')
print(f'• Text-based titles: {len(df) - numeric_count:,} ({(len(df) - numeric_count)/len(df)*100:.1f}%)')

if numeric_count > 0:
    print(f'⚠️  WARNING: Found {numeric_count} pure numeric titles')
    print('Examples:', df[numeric_titles]['title'].head(5).tolist())
else:
    print('✅ GOOD: All titles are text-based')

# Karakter çeşitliliği analizi
print(f'\nCHARACTER DIVERSITY ANALYSIS:')
all_chars = set(''.join(df['title'].fillna('').astype(str)))
special_chars = [char for char in all_chars if not char.isalnum() and char != ' ']
print(f'• Unique characters found: {len(all_chars)}')
print(f'• Special characters: {len(special_chars)} - {special_chars[:20]}')

# =============================================================================
# PHASE 4: BOŞ ALAN YOĞUNLUĞU ANALİZİ
# =============================================================================
print('\n\n🔍 PHASE 4: NULL DENSITY ANALYSIS')
print('-'*50)

null_count = df['title'].isnull().sum()
null_percentage = (null_count / len(df)) * 100

print(f'NULL STATISTICS:')
print(f'• Null count: {null_count}')
print(f'• Null percentage: {null_percentage:.3f}%')

if null_count == 0:
    print('✅ EXCELLENT: No null values found')
    print('📋 RECOMMENDATION: Column has perfect completeness - no action required')
else:
    print(f'⚠️  WARNING: {null_count} null values detected')
    print('📋 NULL FILLING RECOMMENDATIONS:')
    print('1. Use "Unknown Position" as placeholder')
    print('2. Use company name + "Position" if available')
    print('3. Use job function information if available')
    print('4. Mark as "Title Not Specified"')

# Boş string kontrolü
empty_strings = (df['title'] == '').sum()
whitespace_only = df['title'].str.strip().eq('').sum()

print(f'\nEMPTY CONTENT CHECK:')
print(f'• Empty strings: {empty_strings}')
print(f'• Whitespace-only: {whitespace_only}')

# =============================================================================
# PHASE 5: VERİ TİPİ OPTİMİZASYONU
# =============================================================================
print('\n\n🔍 PHASE 5: DATA TYPE OPTIMIZATION')
print('-'*50)

current_memory = df['title'].memory_usage(deep=True) / 1024**2
print(f'CURRENT MEMORY USAGE: {current_memory:.2f} MB')

# Kategorik veri olabilirlik analizi
unique_ratio = df['title'].nunique() / len(df)
print(f'UNIQUE RATIO: {unique_ratio:.3f}')

if unique_ratio < 0.5:
    print('📋 RECOMMENDATION: Convert to categorical dtype for memory optimization')
    print(f'• Estimated memory savings: ~{current_memory * 0.6:.2f} MB')
    print('• Implementation: df["title"] = df["title"].astype("category")')
else:
    print('📋 RECOMMENDATION: Keep as object dtype')
    print('• High unique ratio makes categorical conversion less beneficial')

# String length analizi
title_lengths = df['title'].str.len()
print(f'\nSTRING LENGTH STATISTICS:')
print(f'• Min length: {title_lengths.min()}')
print(f'• Max length: {title_lengths.max()}')
print(f'• Mean length: {title_lengths.mean():.1f}')
print(f'• 95th percentile: {title_lengths.quantile(0.95):.0f}')

# =============================================================================
# PHASE 6: FORMAT STANDARDIZASYONU
# =============================================================================
print('\n\n🔍 PHASE 6: FORMAT STANDARDIZATION ANALYSIS')
print('-'*50)

# Case sensitivity analizi
print('CASE SENSITIVITY ISSUES:')
title_variations = {}
for title in df['title'].dropna():
    title_lower = title.lower()
    if title_lower not in title_variations:
        title_variations[title_lower] = []
    title_variations[title_lower].append(title)

case_issues = {k: v for k, v in title_variations.items() if len(set(v)) > 1}
print(f'• Titles with case variations: {len(case_issues)}')

if len(case_issues) > 0:
    print('📋 CASE STANDARDIZATION NEEDED:')
    case_count = 0
    for lowercase, variations in list(case_issues.items())[:10]:
        if len(variations) > 1:
            case_count += 1
            unique_variations = list(set(variations))
            print(f'{case_count:2d}. {unique_variations} (appears {len(variations)} times)')

# Türkçe karakter tutarsızlıkları
print(f'\nTURKISH CHARACTER INCONSISTENCIES:')
char_replacements = {
    'ı': 'i', 'ğ': 'g', 'ü': 'u', 'ş': 's', 'ö': 'o', 'ç': 'c',
    'İ': 'I', 'Ğ': 'G', 'Ü': 'U', 'Ş': 'S', 'Ö': 'O', 'Ç': 'C'
}

turkish_issues = []
for title in df['title'].dropna().unique():
    normalized = title
    for tr_char, en_char in char_replacements.items():
        normalized = normalized.replace(tr_char, en_char)
    
    if normalized != title and normalized in df['title'].values:
        turkish_issues.append((title, normalized))

print(f'• Turkish-English character conflicts: {len(turkish_issues)}')
if len(turkish_issues) > 0:
    print('Examples:')
    for original, normalized in turkish_issues[:5]:
        print(f'  "{original}" vs "{normalized}"')

# =============================================================================
# PHASE 7: ÇOĞULLAŞMIŞ SÜTUN ANALİZİ
# =============================================================================
print('\n\n🔍 PHASE 7: MULTIPLE COLUMN PATTERN ANALYSIS')
print('-'*50)

# Title ile ilgili diğer sütunları tespit et
title_related_columns = [col for col in df.columns if 'title' in col.lower()]
print(f'TITLE-RELATED COLUMNS FOUND: {len(title_related_columns)}')
for i, col in enumerate(title_related_columns, 1):
    null_pct = df[col].isnull().sum() / len(df) * 100
    unique_count = df[col].nunique()
    print(f'{i}. {col} - Null: {null_pct:.1f}%, Unique: {unique_count:,}')

if len(title_related_columns) > 1:
    print('\n📋 MULTIPLE TITLE COLUMN STRATEGY:')
    print('• Primary: "title" (original job posting title)')
    print('• Secondary: "standardizedTitle" (normalized version)')
    print('• Consider: Create consolidated title hierarchy')
    print('• Action: Merge insights from both columns')

# =============================================================================
# PHASE 8: DİĞER SÜTUNLARLA BENZERLİK ANALİZİ
# =============================================================================
print('\n\n🔍 PHASE 8: SIMILARITY WITH OTHER COLUMNS')
print('-'*50)

def jaccard_similarity(set1, set2):
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union if union > 0 else 0

# Metin sütunları ile karşılaştır
text_columns = ['standardizedTitle', 'formattedLocation', 'companyName']
existing_text_cols = [col for col in text_columns if col in df.columns]

print('SIMILARITY ANALYSIS WITH TEXT COLUMNS:')
title_words = set()
for title in df['title'].dropna():
    words = re.findall(r'\b\w+\b', title.lower())
    title_words.update(words)

for col in existing_text_cols:
    col_words = set()
    for text in df[col].dropna():
        words = re.findall(r'\b\w+\b', str(text).lower())
        col_words.update(words)
    
    similarity = jaccard_similarity(title_words, col_words)
    print(f'• title vs {col}: {similarity:.3f} similarity')
    
    if similarity > 0.8:
        print(f'  ⚠️  HIGH SIMILARITY - Consider consolidation')
    elif similarity > 0.5:
        print(f'  📋 MODERATE SIMILARITY - Review for optimization')
    else:
        print(f'  ✅ INDEPENDENT CONTENT')

# Duplicate detection with other columns
print(f'\nDUPLICATE CONTENT DETECTION:')
for col in existing_text_cols:
    if col in df.columns:
        matching_count = (df['title'] == df[col]).sum()
        print(f'• Identical to {col}: {matching_count} records ({matching_count/len(df)*100:.2f}%)')

# =============================================================================
# FINAL RECOMMENDATIONS
# =============================================================================
print('\n\n📋 FINAL RECOMMENDATIONS SUMMARY')
print('='*50)

recommendations = []

# Data quality
if null_count == 0:
    recommendations.append('✅ Data Quality: Excellent - No null values')
else:
    recommendations.append(f'⚠️  Data Quality: {null_count} nulls need filling')

# Type optimization
if unique_ratio < 0.5:
    recommendations.append('🔧 Optimization: Convert to categorical dtype')
else:
    recommendations.append('✅ Type: Keep current object dtype')

# Standardization
if len(case_issues) > 0:
    recommendations.append('🔧 Standardization: Apply case normalization')

if len(turkish_issues) > 0:
    recommendations.append('🔧 Character Fix: Resolve Turkish-English conflicts')

# Business value
recommendations.append('💡 Feature Engineering: Extract seniority level')
recommendations.append('💡 Feature Engineering: Extract department/function')
recommendations.append('💡 Feature Engineering: Create title length category')

print('\nACTION ITEMS:')
for i, rec in enumerate(recommendations, 1):
    print(f'{i}. {rec}')

print('\n' + '='*80)
print('ANALYSIS COMPLETED - TITLE COLUMN READY FOR OPTIMIZATION')
print('='*80) 