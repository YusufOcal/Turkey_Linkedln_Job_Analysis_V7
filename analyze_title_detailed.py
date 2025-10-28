import pandas as pd
import numpy as np
import re
from collections import Counter
import unicodedata

# Dataset'i oku
df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')

print('='*80)
print('TITLE COLUMN - DETAILED TARGET VARIABLE ANALYSIS')
print('='*80)

# =============================================================================
# 1. DETAYLI CASE NORMALİZASYONU STRATEJİSİ
# =============================================================================
print('\n🔧 1. DETAILED CASE NORMALIZATION STRATEGY')
print('-'*60)

print('CASE VARIATION DETECTION & ANALYSIS:')

# Case variation'ları tespit et
case_variations = {}
for title in df['title'].dropna():
    title_lower = title.lower()
    if title_lower not in case_variations:
        case_variations[title_lower] = set()
    case_variations[title_lower].add(title)

# Sadece birden fazla variation olanları al
case_issues = {k: list(v) for k, v in case_variations.items() if len(v) > 1}

print(f'• Total case variation groups: {len(case_issues)}')
print(f'• Total affected records: {sum(len(variations) for variations in case_issues.values())}')

print('\nDETAILED CASE ISSUES:')
for i, (lowercase_key, variations) in enumerate(list(case_issues.items())[:15], 1):
    variations_with_counts = []
    for var in variations:
        count = (df['title'] == var).sum()
        variations_with_counts.append((var, count))
    
    variations_with_counts.sort(key=lambda x: x[1], reverse=True)
    
    print(f'\n{i:2d}. Case Group: "{lowercase_key}"')
    for var, count in variations_with_counts:
        print(f'    "{var}" → {count} occurrences')

print('\n📋 CASE NORMALIZATION STRATEGY:')
print('1. DETECTION RULES:')
print('   • iOS, DevOps, AI, UI/UX → Keep tech abbreviations uppercase')
print('   • Company names → Title case (first letter upper)')
print('   • Turkish words → Standard capitalization rules')
print('   • Acronyms → ALL CAPS or Title case based on context')

print('\n2. NORMALIZATION ALGORITHM:')
print('   Step 1: Identify tech terms, acronyms, company names')
print('   Step 2: Apply context-specific rules')
print('   Step 3: Apply standard title case for remaining words')
print('   Step 4: Handle Turkish-specific capitalization')

# Örneklerle normalization strategy
print('\n3. NORMALIZATION EXAMPLES:')
normalization_examples = [
    ('IOS Developer', 'iOS Developer', 'Tech abbreviation correction'),
    ('Devops Engineer', 'DevOps Engineer', 'Tech term standardization'),
    ('.Net Developer', '.NET Developer', 'Framework name standardization'),
    ('CRA', 'CRA', 'Acronym - keep uppercase'),
    ('Satış danışmanı', 'Satış Danışmanı', 'Turkish title case'),
    ('SOLUTION CONSULTANT', 'Solution Consultant', 'Standard title case'),
]

for original, normalized, reason in normalization_examples:
    print(f'   "{original}" → "{normalized}" ({reason})')

# =============================================================================
# 2. EMOJİ VE ÖZEL KARAKTER ANALİZİ
# =============================================================================
print('\n\n🧹 2. EMOJI & SPECIAL CHARACTER CLEANING ANALYSIS')
print('-'*60)

# Tüm karakterleri analiz et
all_chars = set(''.join(df['title'].fillna('').astype(str)))

# Karakter kategorilerini ayır
letters = set()
digits = set()
punctuation = set()
emojis = set()
special_chars = set()

for char in all_chars:
    if char.isalpha():
        letters.add(char)
    elif char.isdigit():
        digits.add(char)
    elif char in '.,!?;:()[]{}"\'-/\\&*+=%$@#':
        punctuation.add(char)
    elif ord(char) > 127:  # Non-ASCII
        category = unicodedata.category(char)
        if category.startswith('So'):  # Symbol, other (emojis)
            emojis.add(char)
        else:
            special_chars.add(char)
    else:
        special_chars.add(char)

print(f'CHARACTER INVENTORY:')
print(f'• Letters: {len(letters)} - {sorted(list(letters))[:20]}...')
print(f'• Digits: {len(digits)} - {sorted(list(digits))}')
print(f'• Punctuation: {len(punctuation)} - {sorted(list(punctuation))}')
print(f'• Emojis: {len(emojis)} - {list(emojis)}')
print(f'• Special chars: {len(special_chars)} - {sorted(list(special_chars))}')

# Emoji/özel karakter içeren title'ları bul
emoji_titles = []
special_char_titles = []

for title in df['title'].dropna():
    has_emoji = any(char in emojis for char in title)
    has_special = any(char in special_chars for char in title)
    
    if has_emoji:
        emoji_titles.append(title)
    if has_special:
        special_char_titles.append(title)

print(f'\nTITLES WITH PROBLEMATIC CHARACTERS:')
print(f'• Emoji titles: {len(emoji_titles)}')
print(f'• Special char titles: {len(special_char_titles)}')

if emoji_titles:
    print(f'\nEMOJI EXAMPLES:')
    for i, title in enumerate(emoji_titles[:10], 1):
        cleaned = re.sub(r'[^\w\s\-.,()&/]', '', title)
        print(f'{i:2d}. Original: "{title}"')
        print(f'    Cleaned:  "{cleaned.strip()}"')

if special_char_titles:
    print(f'\nSPECIAL CHARACTER EXAMPLES:')
    for i, title in enumerate(special_char_titles[:10], 1):
        # Özel karakterleri temizle ama gerekli olanları koru
        cleaned = re.sub(r'[^\w\s\-.,()&/]', '', title)
        print(f'{i:2d}. Original: "{title}"')
        print(f'    Cleaned:  "{cleaned.strip()}"')

print('\n📋 CLEANING STRATEGY:')
print('1. PRESERVE ESSENTIAL CHARACTERS:')
print('   • Letters (a-z, A-Z, Turkish chars)')
print('   • Numbers (0-9)')
print('   • Basic punctuation: - . , ( ) & /')
print('   • Spaces')

print('\n2. REMOVE PROBLEMATIC CHARACTERS:')
print('   • Emojis (🕹️, 🆕, 🏕️, etc.)')
print('   • Special symbols (quotes, dashes, etc.)')
print('   • Tab characters (\\t)')
print('   • Non-breaking spaces (\\xa0)')

print('\n3. CLEANING ALGORITHM:')
print('   def clean_title(title):')
print('       # Remove emojis and special unicode')
print('       cleaned = re.sub(r\'[^\\w\\s\\-.,()&/]\', \'\', title)')
print('       # Remove extra spaces')
print('       cleaned = re.sub(r\'\\s+\', \' \', cleaned)')
print('       return cleaned.strip()')

# =============================================================================
# 3. KARAKTER UZUNLUĞU DETAYLI ANALİZİ
# =============================================================================
print('\n\n📏 3. CHARACTER LENGTH DETAILED ANALYSIS')
print('-'*60)

title_lengths = df['title'].str.len()

print(f'LENGTH STATISTICS:')
print(f'• Min length: {title_lengths.min()} characters')
print(f'• Max length: {title_lengths.max()} characters')
print(f'• Mean length: {title_lengths.mean():.1f} characters')
print(f'• Median length: {title_lengths.median():.1f} characters')
print(f'• Std deviation: {title_lengths.std():.1f} characters')

# Percentile analizi
percentiles = [5, 10, 25, 50, 75, 90, 95, 99]
print(f'\nPERCENTILE ANALYSIS:')
for p in percentiles:
    value = title_lengths.quantile(p/100)
    print(f'• {p:2d}th percentile: {value:.0f} characters')

# Uzunluk kategorileri
print(f'\nLENGTH CATEGORIES:')
very_short = (title_lengths <= 10).sum()
short = ((title_lengths > 10) & (title_lengths <= 20)).sum()
medium = ((title_lengths > 20) & (title_lengths <= 40)).sum()
long = ((title_lengths > 40) & (title_lengths <= 60)).sum()
very_long = (title_lengths > 60).sum()

print(f'• Very Short (≤10 chars): {very_short:,} ({very_short/len(df)*100:.1f}%)')
print(f'• Short (11-20 chars): {short:,} ({short/len(df)*100:.1f}%)')
print(f'• Medium (21-40 chars): {medium:,} ({medium/len(df)*100:.1f}%)')
print(f'• Long (41-60 chars): {long:,} ({long/len(df)*100:.1f}%)')
print(f'• Very Long (>60 chars): {very_long:,} ({very_long/len(df)*100:.1f}%)')

# En kısa ve en uzun title'lar
print(f'\nEXTREME LENGTH EXAMPLES:')

print(f'SHORTEST TITLES ({title_lengths.min()} chars):')
shortest_titles = df[title_lengths == title_lengths.min()]['title'].unique()
for i, title in enumerate(shortest_titles[:5], 1):
    print(f'{i}. "{title}" ({len(title)} chars)')

print(f'\nLONGEST TITLES ({title_lengths.max()} chars):')
longest_titles = df[title_lengths == title_lengths.max()]['title'].unique()
for i, title in enumerate(longest_titles[:3], 1):
    print(f'{i}. "{title}"')
    print(f'   Length: {len(title)} chars')

# Uzunluk ile quality ilişkisi
print(f'\nLENGTH vs BUSINESS VALUE ANALYSIS:')
print(f'• Very short titles may lack descriptive information')
print(f'• Very long titles may contain redundant information')
print(f'• Optimal range appears to be 20-40 characters ({medium/len(df)*100:.1f}% of dataset)')

# Word count analizi
word_counts = df['title'].str.split().str.len()
print(f'\nWORD COUNT ANALYSIS:')
print(f'• Min words: {word_counts.min()}')
print(f'• Max words: {word_counts.max()}')
print(f'• Mean words: {word_counts.mean():.1f}')
print(f'• Median words: {word_counts.median():.1f}')

# =============================================================================
# 4. DATA QUALITY ASSESSMENT
# =============================================================================
print('\n\n✅ 4. TARGET VARIABLE QUALITY ASSESSMENT')
print('-'*60)

print('QUALITY METRICS FOR TARGET VARIABLE:')
print(f'• Completeness: {((len(df) - df["title"].isnull().sum()) / len(df) * 100):.1f}% ✅')
print(f'• Uniqueness: {(df["title"].nunique() / len(df) * 100):.1f}% ✅')
print(f'• Consistency: Case issues in {len(case_issues)} groups ⚠️')
print(f'• Cleanliness: {len(emoji_titles + special_char_titles)} titles need cleaning ⚠️')

print('\n📋 PREPROCESSING PRIORITY FOR TARGET VARIABLE:')
print('1. 🔧 IMMEDIATE (Critical for model):')
print('   • Remove emojis and special characters')
print('   • Standardize case variations')
print('   • Trim whitespace and normalize spacing')

print('\n2. 🎯 SECONDARY (Enhancement):')
print('   • Create length categories')
print('   • Extract semantic features (seniority, department)')
print('   • Develop title complexity score')

print('\n3. 📊 VALIDATION (Quality check):')
print('   • Verify no information loss in cleaning')
print('   • Validate case standardization accuracy')
print('   • Check for introduced duplicates')

print('\n' + '='*80)
print('TARGET VARIABLE ANALYSIS COMPLETED')
print('READY FOR DETAILED PREPROCESSING IMPLEMENTATION')
print('='*80) 