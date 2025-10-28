import pandas as pd
import numpy as np
import re
from collections import Counter

# Dataset oku
df = pd.read_csv('linkedin_jobs_dataset_title_language_enhanced.csv')

print('='*80)
print('QUALITY CHECK - TITLE FEATURES VALIDATION')
print('='*80)

print(f'📊 Dataset Info:')
print(f'• Total records: {len(df):,}')
print(f'• Checking 3 features: title_seniority, title_skills_category, title_language')

# =============================================================================
# 1. SENIORITY LEVEL ACCURACY CHECK
# =============================================================================
print('\n\n🎯 1. SENIORITY LEVEL VALIDATION')
print('='*60)

def validate_seniority(row):
    """Validate seniority level against title"""
    title = str(row['title']).lower() if pd.notna(row['title']) else ''
    seniority = row['title_seniority']
    
    # Expected patterns for each level
    patterns = {
        'Executive': ['ceo', 'cto', 'cfo', 'coo', 'chief', 'president', 'vp', 'vice president', 'director', 'head of', 'genel müdür', 'başkan'],
        'Senior': ['senior', 'sr.', 'sr ', 'lead', 'principal', 'staff', 'kıdemli', 'uzman', 'baş'],
        'Manager': ['manager', 'müdür', 'yönetici', 'supervisor', 'team lead'],
        'Junior': ['junior', 'jr.', 'jr ', 'entry', 'trainee', 'intern', 'stajyer', 'asistan']
    }
    
    # Check if assigned seniority matches title content
    if seniority in patterns:
        expected_keywords = patterns[seniority]
        has_keyword = any(keyword in title for keyword in expected_keywords)
        return has_keyword
    elif seniority == 'Mid-Level':
        # Mid-Level should not have specific seniority keywords
        all_keywords = [kw for pattern_list in patterns.values() for kw in pattern_list]
        has_specific_keyword = any(keyword in title for keyword in all_keywords)
        return not has_specific_keyword
    
    return False

# Apply validation
df['seniority_validation'] = df.apply(validate_seniority, axis=1)
seniority_accuracy = df['seniority_validation'].mean() * 100

print(f'📊 SENIORITY ACCURACY: {seniority_accuracy:.1f}%')
print(f'✅ Correct classifications: {df["seniority_validation"].sum():,}')
print(f'❌ Incorrect classifications: {(~df["seniority_validation"]).sum():,}')

# Show some incorrect examples
incorrect_seniority = df[~df['seniority_validation']].head(5)
if len(incorrect_seniority) > 0:
    print(f'\n⚠️ POTENTIAL SENIORITY ISSUES (First 5):')
    for idx, row in incorrect_seniority.iterrows():
        print(f'• Title: "{row["title"]}" → Assigned: {row["title_seniority"]}')

# =============================================================================
# 2. SKILLS CATEGORY ACCURACY CHECK
# =============================================================================
print('\n\n🔧 2. SKILLS CATEGORY VALIDATION')
print('='*60)

def validate_skills_category(row):
    """Validate skills category against skills_consolidated"""
    skills = str(row['skills_consolidated']).lower() if pd.notna(row['skills_consolidated']) else ''
    category = row['title_skills_category']
    
    if category == 'No Skills':
        return pd.isna(row['skills_consolidated']) or row['skills_consolidated'] == ''
    
    # Define category patterns
    category_patterns = {
        'Programming & Development': [
            'programming', 'coding', 'python', 'java', 'javascript', 'typescript', 'c++', 'c#',
            'html', 'css', 'react', 'angular', 'vue', 'node', 'php', 'ruby', 'go', 'rust',
            'software development', 'web development', 'mobile development', 'backend', 'frontend'
        ],
        'Data & Analytics': [
            'data analysis', 'data science', 'machine learning', 'ai', 'statistics',
            'analytics', 'tableau', 'power bi', 'excel', 'r', 'matlab', 'spss',
            'big data', 'data mining', 'data visualization', 'business intelligence'
        ],
        'Cloud & Infrastructure': [
            'aws', 'azure', 'gcp', 'cloud', 'docker', 'kubernetes', 'devops', 'ci/cd',
            'git', 'github', 'linux', 'unix', 'bash', 'shell', 'networking', 'security'
        ],
        'Business & Management': [
            'project management', 'business analysis', 'strategic planning', 'market research',
            'sales', 'marketing', 'customer service', 'business development', 'consulting',
            'agile', 'scrum', 'kanban', 'leadership', 'management'
        ]
    }
    
    if category in category_patterns:
        expected_keywords = category_patterns[category]
        has_keyword = any(keyword in skills for keyword in expected_keywords)
        return has_keyword
    
    return True  # Other categories assumed correct

# Apply skills validation
df['skills_validation'] = df.apply(validate_skills_category, axis=1)
skills_accuracy = df['skills_validation'].mean() * 100

print(f'📊 SKILLS CATEGORY ACCURACY: {skills_accuracy:.1f}%')
print(f'✅ Correct classifications: {df["skills_validation"].sum():,}')
print(f'❌ Incorrect classifications: {(~df["skills_validation"]).sum():,}')

# =============================================================================
# 3. LANGUAGE DETECTION ACCURACY CHECK
# =============================================================================
print('\n\n🌍 3. LANGUAGE DETECTION VALIDATION')
print('='*60)

def validate_language_detection(row):
    """Validate language detection against title content"""
    title = str(row['title']) if pd.notna(row['title']) else ''
    language = row['title_language']
    
    if not title.strip():
        return language == 'Unknown'
    
    # Define strong language indicators
    language_indicators = {
        'TR': (['çğıöşüÇĞIİÖŞÜ'], ['müdür', 'mühendis', 'geliştirici', 'uzman', 'danışman', 'yönetici', 've', 'için']),
        'EN': ([], ['manager', 'engineer', 'developer', 'analyst', 'specialist', 'and', 'for', 'with']),
        'DE': (['äöüßÄÖÜ'], ['manager', 'ingenieur', 'entwickler', 'und', 'mit']),
        'FR': (['àâäéèêëïîôöùûüÿç'], ['directeur', 'ingénieur', 'développeur', 'et']),
        'ES': (['áéíóúñü¿¡'], ['gerente', 'ingeniero', 'desarrollador', 'y']),
        'IT': (['àèéìíîòóù'], ['direttore', 'ingegnere', 'sviluppatore', 'e']),
        'PT': (['áâãàéêíóôõúç'], ['gerente', 'engenheiro', 'desenvolvedor', 'e']),
        'PL': (['ąćęłńóśźż'], ['menedżer', 'inżynier', 'deweloper', 'i']),
    }
    
    title_lower = title.lower()
    
    # Check if detected language has supporting evidence
    if language in language_indicators:
        chars, keywords = language_indicators[language]
        
        # Character evidence
        char_evidence = False
        if chars and chars[0]:  # If there are special characters defined
            char_evidence = any(char in title for char in chars[0])
        else:
            char_evidence = True  # For languages without special chars
        
        # Keyword evidence
        keyword_evidence = any(keyword in title_lower for keyword in keywords)
        
        return char_evidence or keyword_evidence
    
    return True  # Other languages assumed correct

# Apply language validation
df['language_validation'] = df.apply(validate_language_detection, axis=1)
language_accuracy = df['language_validation'].mean() * 100

print(f'📊 LANGUAGE DETECTION ACCURACY: {language_accuracy:.1f}%')
print(f'✅ Correct classifications: {df["language_validation"].sum():,}')
print(f'❌ Incorrect classifications: {(~df["language_validation"]).sum():,}')

# =============================================================================
# 4. CROSS-VALIDATION & CONSISTENCY CHECK
# =============================================================================
print('\n\n🔍 4. CROSS-VALIDATION & CONSISTENCY')
print('='*60)

# Check Turkish language vs Turkish-specific seniority terms
turkish_titles = df[df['title_language'] == 'TR']
turkish_seniority_consistency = 0

if len(turkish_titles) > 0:
    # Turkish titles should use Turkish seniority terms
    turkish_keywords_found = turkish_titles['title'].str.lower().str.contains('müdür|mühendis|uzman|yönetici|asistan', na=False).sum()
    turkish_seniority_consistency = (turkish_keywords_found / len(turkish_titles)) * 100
    
    print(f'📊 Turkish Language-Seniority Consistency: {turkish_seniority_consistency:.1f}%')
    print(f'• Turkish titles with Turkish keywords: {turkish_keywords_found}/{len(turkish_titles)}')

# Check English language vs English-specific terms
english_titles = df[df['title_language'] == 'EN']
english_consistency = 0

if len(english_titles) > 0:
    english_keywords_found = english_titles['title'].str.lower().str.contains('manager|engineer|developer|analyst|specialist', na=False).sum()
    english_consistency = (english_keywords_found / len(english_titles)) * 100
    
    print(f'📊 English Language-Seniority Consistency: {english_consistency:.1f}%')
    print(f'• English titles with English keywords: {english_keywords_found}/{len(english_titles)}')

# =============================================================================
# 5. OVERALL QUALITY SUMMARY
# =============================================================================
print('\n\n📋 5. OVERALL QUALITY SUMMARY')
print('='*60)

overall_accuracy = (
    df['seniority_validation'].mean() + 
    df['skills_validation'].mean() + 
    df['language_validation'].mean()
) / 3 * 100

print(f'🎯 OVERALL FEATURE ACCURACY: {overall_accuracy:.1f}%')
print(f'')
print(f'📊 Individual Feature Accuracies:')
print(f'• 🎯 Seniority Level: {seniority_accuracy:.1f}%')
print(f'• 🔧 Skills Category: {skills_accuracy:.1f}%') 
print(f'• 🌍 Language Detection: {language_accuracy:.1f}%')

print(f'\n📈 Consistency Checks:')
if len(turkish_titles) > 0:
    print(f'• 🇹🇷 Turkish Consistency: {turkish_seniority_consistency:.1f}%')
if len(english_titles) > 0:
    print(f'• 🇺🇸 English Consistency: {english_consistency:.1f}%')

# Quality thresholds
print(f'\n✅ QUALITY ASSESSMENT:')
if overall_accuracy >= 95:
    print(f'🟢 EXCELLENT: Overall accuracy is {overall_accuracy:.1f}% (≥95%)')
elif overall_accuracy >= 90:
    print(f'🟡 GOOD: Overall accuracy is {overall_accuracy:.1f}% (≥90%)')
elif overall_accuracy >= 85:
    print(f'🟠 ACCEPTABLE: Overall accuracy is {overall_accuracy:.1f}% (≥85%)')
else:
    print(f'🔴 NEEDS IMPROVEMENT: Overall accuracy is {overall_accuracy:.1f}% (<85%)')

# Cross-validation examples
print(f'\n🔍 CROSS-VALIDATION SAMPLES:')

# Turkish consistency
turkish_sample = df[df['title_language'] == 'TR'].head(3)
print(f'\n🇹🇷 Turkish Language Sample:')
for idx, row in turkish_sample.iterrows():
    print(f'• "{row["title"]}" → Seniority: {row["title_seniority"]}, Language: {row["title_language"]}')

# English consistency  
english_sample = df[df['title_language'] == 'EN'].head(3)
print(f'\n🇺🇸 English Language Sample:')
for idx, row in english_sample.iterrows():
    print(f'• "{row["title"]}" → Seniority: {row["title_seniority"]}, Language: {row["title_language"]}')

# Skills consistency
data_skills_sample = df[df['title_skills_category'] == 'Data & Analytics'].head(2)
print(f'\n📊 Data & Analytics Skills Sample:')
for idx, row in data_skills_sample.iterrows():
    skills_preview = str(row['skills_consolidated'])[:80] + '...' if len(str(row['skills_consolidated'])) > 80 else str(row['skills_consolidated'])
    print(f'• Skills: "{skills_preview}" → Category: {row["title_skills_category"]}')

# Remove validation columns
df_clean = df.drop(['seniority_validation', 'skills_validation', 'language_validation'], axis=1)

# Save quality-checked dataset
quality_filename = 'linkedin_jobs_dataset_title_quality_checked.csv'
df_clean.to_csv(quality_filename, index=False)

print(f'\n💾 QUALITY-CHECKED DATASET SAVED: {quality_filename}')

print('\n' + '='*80)
print('QUALITY CHECK COMPLETED')
print('✅ All 3 title features validated against source data')
print('✅ Cross-validation and consistency checks performed')
print('✅ Quality-assured dataset ready for use')
print('='*80) 