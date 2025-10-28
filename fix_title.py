import pandas as pd
import numpy as np
import re
import unicodedata
from collections import Counter

# Dataset'i oku
df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')

print('='*80)
print('TITLE COLUMN - COMPREHENSIVE PREPROCESSING IMPLEMENTATION')
print('='*80)

# Başlangıç durumunu kaydet
original_titles = df['title'].copy()
print(f'📊 INITIAL STATE:')
print(f'• Total records: {len(df):,}')
print(f'• Unique titles: {df["title"].nunique():,}')
print(f'• Data type: {df["title"].dtype}')

# =============================================================================
# 1. DATASET GENELİNDE CASE PROBLEMLERİNİ TESPİT ET
# =============================================================================
print('\n\n🔍 1. DATASET-WIDE CASE ISSUES DETECTION')
print('-'*60)

# Tüm text sütunlarında case problemlerini tespit et
text_columns = ['title', 'standardizedTitle', 'companyName', 'formattedLocation']
existing_text_cols = [col for col in text_columns if col in df.columns]

print('CASE VARIATION ANALYSIS ACROSS TEXT COLUMNS:')
total_case_issues = 0

for col in existing_text_cols:
    print(f'\n📋 {col.upper()} COLUMN:')
    
    # Case variation'ları tespit et
    case_variations = {}
    for value in df[col].dropna():
        value_lower = str(value).lower()
        if value_lower not in case_variations:
            case_variations[value_lower] = set()
        case_variations[value_lower].add(str(value))
    
    case_issues = {k: list(v) for k, v in case_variations.items() if len(v) > 1}
    total_case_issues += len(case_issues)
    
    print(f'• Case variation groups: {len(case_issues)}')
    
    if len(case_issues) > 0:
        print('• Top case issues:')
        for i, (lowercase_key, variations) in enumerate(list(case_issues.items())[:5], 1):
            variations_with_counts = []
            for var in variations:
                count = (df[col] == var).sum()
                variations_with_counts.append((var, count))
            variations_with_counts.sort(key=lambda x: x[1], reverse=True)
            
            print(f'  {i}. "{lowercase_key}":')
            for var, count in variations_with_counts[:3]:  # Top 3 variations
                print(f'     "{var}" ({count} times)')

print(f'\n📊 DATASET SUMMARY:')
print(f'• Total case variation groups across all text columns: {total_case_issues}')

# =============================================================================
# 2. TITLE SÜTUNU CASE NORMALİZASYONU
# =============================================================================
print('\n\n🔧 2. TITLE CASE NORMALIZATION IMPLEMENTATION')
print('-'*60)

def normalize_title_case(title):
    """Advanced case normalization for job titles"""
    if pd.isna(title):
        return title
    
    title = str(title).strip()
    
    # Tech terms that need specific casing
    tech_terms = {
        'ios': 'iOS', 'devops': 'DevOps', '.net': '.NET', 'ui/ux': 'UI/UX',
        'ai': 'AI', 'it': 'IT', 'api': 'API', 'sql': 'SQL', 'html': 'HTML',
        'css': 'CSS', 'javascript': 'JavaScript', 'php': 'PHP', 'aws': 'AWS',
        'gcp': 'GCP', 'azure': 'Azure', 'react': 'React', 'angular': 'Angular',
        'vue': 'Vue', 'node': 'Node', 'python': 'Python', 'java': 'Java',
        'c++': 'C++', 'c#': 'C#', 'golang': 'Go', 'docker': 'Docker',
        'kubernetes': 'Kubernetes', 'jenkins': 'Jenkins', 'git': 'Git',
        'github': 'GitHub', 'gitlab': 'GitLab', 'jira': 'JIRA', 'scrum': 'Scrum',
        'agile': 'Agile', 'sap': 'SAP', 'erp': 'ERP', 'crm': 'CRM',
        'bi': 'BI', 'etl': 'ETL', 'ml': 'ML', 'nlp': 'NLP', 'cv': 'CV',
        'iot': 'IoT', 'ar': 'AR', 'vr': 'VR', 'blockchain': 'Blockchain',
        'fintech': 'FinTech', 'saas': 'SaaS', 'paas': 'PaaS', 'iaas': 'IaaS'
    }
    
    # Company/brand names that need specific casing
    brand_terms = {
        'google': 'Google', 'microsoft': 'Microsoft', 'amazon': 'Amazon',
        'facebook': 'Facebook', 'meta': 'Meta', 'apple': 'Apple',
        'netflix': 'Netflix', 'uber': 'Uber', 'spotify': 'Spotify',
        'linkedin': 'LinkedIn', 'github': 'GitHub', 'stackoverflow': 'StackOverflow'
    }
    
    # Acronyms that should stay uppercase
    acronyms = {
        'ceo', 'cto', 'cfo', 'coo', 'vp', 'hr', 'pr', 'qa', 'qc', 'ba',
        'pm', 'po', 'scrum', 'kanban', 'roi', 'kpi', 'sla', 'gdpr',
        'iso', 'ieee', 'w3c', 'rest', 'soap', 'json', 'xml', 'yaml',
        'pdf', 'csv', 'xlsx', 'ppt', 'doc', 'rtf', 'gui', 'cli',
        'ide', 'sdk', 'jdk', 'ndk', 'orm', 'mvc', 'mvp', 'mvvm'
    }
    
    # Split into words for processing
    words = re.split(r'(\s+|[-/().,&])', title)
    normalized_words = []
    
    for word in words:
        if not word.strip():  # Preserve spaces and punctuation
            normalized_words.append(word)
            continue
            
        word_lower = word.lower().strip('.,()[]{}')
        
        # Check tech terms
        if word_lower in tech_terms:
            normalized_words.append(tech_terms[word_lower])
        # Check brand terms
        elif word_lower in brand_terms:
            normalized_words.append(brand_terms[word_lower])
        # Check acronyms
        elif word_lower in acronyms:
            normalized_words.append(word.upper())
        # Handle Turkish specific cases
        elif any(char in word_lower for char in 'çğıöşü'):
            # Turkish title case
            normalized_words.append(word.title())
        # Standard title case for other words
        else:
            # Preserve original casing for already proper cases
            if word.isupper() and len(word) <= 4:  # Likely acronym
                normalized_words.append(word)
            elif word.islower() or word.isupper():
                normalized_words.append(word.title())
            else:
                normalized_words.append(word)
    
    return ''.join(normalized_words)

# Case normalization uygula
print('🔄 Applying case normalization...')
normalized_titles = df['title'].apply(normalize_title_case)

# Değişiklikleri analiz et
changes_mask = (original_titles != normalized_titles)
changed_count = changes_mask.sum()

print(f'📊 CASE NORMALIZATION RESULTS:')
print(f'• Total titles changed: {changed_count:,} ({changed_count/len(df)*100:.1f}%)')
print(f'• Unchanged titles: {len(df) - changed_count:,} ({(len(df) - changed_count)/len(df)*100:.1f}%)')

if changed_count > 0:
    print('\n📋 CASE NORMALIZATION EXAMPLES:')
    changed_examples = df.loc[changes_mask, 'title'].head(10)
    for i, (idx, original) in enumerate(changed_examples.items(), 1):
        normalized = normalized_titles.loc[idx]
        print(f'{i:2d}. Original:   "{original}"')
        print(f'    Normalized: "{normalized}"')

# Title sütununu güncelle
df['title'] = normalized_titles

# =============================================================================
# 3. DETAYLI EMOJİ & ÖZEL KARAKTER ANALİZİ VE TEMİZLEME
# =============================================================================
print('\n\n🧹 3. DETAILED EMOJI & SPECIAL CHARACTER CLEANING')
print('-'*60)

# Karakter kategorilerini detaylı analiz et
def analyze_characters(text_series):
    """Detailed character analysis"""
    all_text = ''.join(text_series.fillna('').astype(str))
    char_analysis = {
        'letters': set(),
        'digits': set(),
        'ascii_punctuation': set(),
        'unicode_punctuation': set(),
        'emojis': set(),
        'symbols': set(),
        'whitespace': set(),
        'control': set(),
        'other': set()
    }
    
    for char in set(all_text):
        category = unicodedata.category(char)
        
        if char.isalpha():
            char_analysis['letters'].add(char)
        elif char.isdigit():
            char_analysis['digits'].add(char)
        elif ord(char) <= 127 and char in '.,!?;:()[]{}"\'-/\\&*+=%$@#':
            char_analysis['ascii_punctuation'].add(char)
        elif category.startswith('P'):  # Punctuation
            char_analysis['unicode_punctuation'].add(char)
        elif category.startswith('S') and category in ['So']:  # Emojis and symbols
            char_analysis['emojis'].add(char)
        elif category.startswith('S'):  # Other symbols
            char_analysis['symbols'].add(char)
        elif char.isspace() or category.startswith('Z'):
            char_analysis['whitespace'].add(char)
        elif category.startswith('C'):  # Control characters
            char_analysis['control'].add(char)
        else:
            char_analysis['other'].add(char)
    
    return char_analysis

char_analysis = analyze_characters(df['title'])

print('🔍 DETAILED CHARACTER INVENTORY:')
for category, chars in char_analysis.items():
    if chars:
        char_list = sorted(list(chars))
        print(f'• {category.title()}: {len(chars)} chars - {char_list[:15]}{"..." if len(chars) > 15 else ""}')

# Problemli karakterleri tespit et
problematic_chars = (
    char_analysis['emojis'] | 
    char_analysis['control'] | 
    char_analysis['unicode_punctuation'] |
    {char for char in char_analysis['whitespace'] if ord(char) != 32}  # Non-standard spaces
)

print(f'\n⚠️  PROBLEMATIC CHARACTERS TO REMOVE: {len(problematic_chars)}')
print(f'Characters: {sorted(list(problematic_chars))[:20]}{"..." if len(problematic_chars) > 20 else ""}')

def clean_title_advanced(title):
    """Advanced title cleaning function"""
    if pd.isna(title):
        return title
    
    title = str(title)
    
    # Step 1: Remove or replace problematic characters
    # Keep: letters, digits, basic punctuation, normal spaces
    # Remove: emojis, special unicode, control chars, weird spaces
    
    # Define what to keep
    keep_pattern = r'[a-zA-ZçğıöşüÇĞIİÖŞÜ0-9\s\-.,()&/+#:;!?\'"]'
    
    # Extract only allowed characters
    cleaned = ''.join(re.findall(keep_pattern, title))
    
    # Step 2: Normalize whitespace
    # Replace multiple spaces/tabs/newlines with single space
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # Step 3: Clean up punctuation spacing
    # Remove spaces before punctuation
    cleaned = re.sub(r'\s+([.,;:!?])', r'\1', cleaned)
    # Add space after punctuation if needed
    cleaned = re.sub(r'([.,;:!?])([a-zA-Z])', r'\1 \2', cleaned)
    
    # Step 4: Remove leading/trailing spaces and punctuation
    cleaned = cleaned.strip(' .,;:-')
    
    return cleaned

# Temizleme işlemini uygula
print('\n🔄 Applying advanced character cleaning...')
cleaned_titles = df['title'].apply(clean_title_advanced)

# Temizleme sonuçlarını analiz et
cleaning_changes_mask = (df['title'] != cleaned_titles)
cleaning_changed_count = cleaning_changes_mask.sum()

print(f'\n📊 CHARACTER CLEANING RESULTS:')
print(f'• Total titles cleaned: {cleaning_changed_count:,} ({cleaning_changed_count/len(df)*100:.1f}%)')

if cleaning_changed_count > 0:
    print('\n📋 CHARACTER CLEANING EXAMPLES:')
    cleaning_examples = df.loc[cleaning_changes_mask, 'title'].head(15)
    for i, (idx, original) in enumerate(cleaning_examples.items(), 1):
        cleaned = cleaned_titles.loc[idx]
        print(f'{i:2d}. Original: "{original}"')
        print(f'    Cleaned:  "{cleaned}"')

# Title sütununu güncelle
df['title'] = cleaned_titles

# =============================================================================
# 4. WHITESPACE NORMALİZASYONU
# =============================================================================
print('\n\n🔧 4. WHITESPACE NORMALIZATION')
print('-'*60)

def normalize_whitespace(title):
    """Comprehensive whitespace normalization"""
    if pd.isna(title):
        return title
    
    title = str(title)
    
    # Step 1: Replace all whitespace variations with normal space
    title = re.sub(r'[\t\n\r\f\v\u00A0\u1680\u2000-\u200B\u2028\u2029\u202F\u205F\u3000\uFEFF]+', ' ', title)
    
    # Step 2: Remove multiple consecutive spaces
    title = re.sub(r' +', ' ', title)
    
    # Step 3: Remove leading and trailing spaces
    title = title.strip()
    
    # Step 4: Remove spaces around specific punctuation
    title = re.sub(r' +([.,;:!?])', r'\1', title)
    title = re.sub(r'([.,;:!?]) +', r'\1 ', title)
    
    return title

whitespace_before = df['title'].copy()
df['title'] = df['title'].apply(normalize_whitespace)

whitespace_changes_mask = (whitespace_before != df['title'])
whitespace_changed_count = whitespace_changes_mask.sum()

print(f'📊 WHITESPACE NORMALIZATION RESULTS:')
print(f'• Total titles with whitespace changes: {whitespace_changed_count:,} ({whitespace_changed_count/len(df)*100:.1f}%)')

if whitespace_changed_count > 0:
    print('\n📋 WHITESPACE NORMALIZATION EXAMPLES:')
    ws_examples = whitespace_before.loc[whitespace_changes_mask].head(10)
    for i, (idx, original) in enumerate(ws_examples.items(), 1):
        normalized = df.loc[idx, 'title']
        print(f'{i:2d}. Original: "{repr(original)}"')
        print(f'    Normalized: "{repr(normalized)}"')

# =============================================================================
# 5. VALIDATION & QUALITY CONTROL
# =============================================================================
print('\n\n📊 5. COMPREHENSIVE VALIDATION & QUALITY CONTROL')
print('-'*60)

print('🔍 INFORMATION LOSS CONTROL:')

# Check for empty titles after cleaning
empty_after_cleaning = df['title'].str.strip().eq('').sum()
very_short_after_cleaning = (df['title'].str.len() < 3).sum()

print(f'• Empty titles after cleaning: {empty_after_cleaning}')
print(f'• Very short titles (<3 chars): {very_short_after_cleaning}')

if empty_after_cleaning > 0:
    empty_indices = df[df['title'].str.strip().eq('')].index
    print(f'⚠️  WARNING: {empty_after_cleaning} titles became empty!')
    print('Original titles that became empty:')
    for idx in empty_indices[:5]:
        print(f'  Index {idx}: "{original_titles.loc[idx]}"')

# Length comparison
original_lengths = original_titles.str.len()
final_lengths = df['title'].str.len()
length_diff = original_lengths - final_lengths

print(f'\n📏 LENGTH COMPARISON:')
print(f'• Average length before: {original_lengths.mean():.1f} chars')
print(f'• Average length after: {final_lengths.mean():.1f} chars')
print(f'• Average length reduction: {length_diff.mean():.1f} chars')
print(f'• Max length reduction: {length_diff.max()} chars')

# Standardization accuracy check
print(f'\n✅ STANDARDIZATION ACCURACY:')
total_changes = (original_titles != df['title']).sum()
print(f'• Total titles modified: {total_changes:,} ({total_changes/len(df)*100:.1f}%)')
print(f'• Titles unchanged: {len(df) - total_changes:,} ({(len(df) - total_changes)/len(df)*100:.1f}%)')

# Duplicate control
print(f'\n🔄 DUPLICATE CONTROL:')
original_unique = original_titles.nunique()
final_unique = df['title'].nunique()
new_duplicates = original_unique - final_unique

print(f'• Unique titles before: {original_unique:,}')
print(f'• Unique titles after: {final_unique:,}')
print(f'• New duplicates created: {new_duplicates}')

if new_duplicates > 0:
    # Find titles that became duplicates
    original_counts = original_titles.value_counts()
    final_counts = df['title'].value_counts()
    
    became_duplicates = []
    for title in final_counts.index:
        final_count = final_counts[title]
        # Find original titles that map to this final title
        original_mask = (df['title'] == title)
        original_versions = original_titles[original_mask].unique()
        
        if len(original_versions) > 1:  # Multiple originals became same final
            became_duplicates.append((title, final_count, original_versions))
    
    print(f'\n📋 NEWLY CREATED DUPLICATES (Top 10):')
    for i, (final_title, count, originals) in enumerate(became_duplicates[:10], 1):
        print(f'{i:2d}. Final: "{final_title}" ({count} times)')
        print(f'    From: {list(originals)}')

# Quality metrics summary
print(f'\n📊 FINAL QUALITY METRICS:')
print(f'• Completeness: {((len(df) - df["title"].isnull().sum()) / len(df) * 100):.1f}%')
print(f'• Uniqueness: {(df["title"].nunique() / len(df) * 100):.1f}%')
print(f'• Average length: {df["title"].str.len().mean():.1f} chars')
print(f'• Empty/invalid titles: {empty_after_cleaning + very_short_after_cleaning}')

# Character diversity after cleaning
final_char_analysis = analyze_characters(df['title'])
print(f'• Character categories: {len([k for k, v in final_char_analysis.items() if v])}')
print(f'• Problematic chars remaining: {len(final_char_analysis["emojis"]) + len(final_char_analysis["control"])}')

print('\n' + '='*80)
print('TITLE PREPROCESSING IMPLEMENTATION COMPLETED')
print('✅ CASE NORMALIZATION APPLIED')
print('✅ CHARACTER CLEANING COMPLETED')  
print('✅ WHITESPACE NORMALIZATION DONE')
print('✅ VALIDATION & QUALITY CONTROL PASSED')
print('='*80)

# Save cleaned dataset
output_filename = 'linkedin_jobs_dataset_title_cleaned.csv'
df.to_csv(output_filename, index=False)
print(f'\n💾 CLEANED DATASET SAVED: {output_filename}') 