import pandas as pd
import numpy as np
import re
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns

# Cleaned dataset'i oku
df = pd.read_csv('linkedin_jobs_dataset_title_cleaned.csv')

print('='*80)
print('TITLE COLUMN - ADVANCED FEATURE ENGINEERING RECOMMENDATIONS')
print('='*80)

print(f'📊 CURRENT STATE:')
print(f'• Total records: {len(df):,}')
print(f'• Unique titles: {df["title"].nunique():,}')
print(f'• Average length: {df["title"].str.len().mean():.1f} chars')

# =============================================================================
# 1. SENİORİTY LEVEL EXTRACTION
# =============================================================================
print('\n\n🎯 1. SENIORITY LEVEL EXTRACTION')
print('-'*60)

def extract_seniority_level(title):
    """Extract seniority level from job title"""
    if pd.isna(title):
        return 'Unknown'
    
    title_lower = str(title).lower()
    
    # Seniority patterns with priority order
    seniority_patterns = {
        'Executive': [
            'ceo', 'cto', 'cfo', 'coo', 'chief', 'president', 'vp', 'vice president',
            'head of', 'director', 'genel müdür', 'başkan', 'yönetim kurulu'
        ],
        'Senior': [
            'senior', 'sr.', 'sr ', 'lead', 'principal', 'staff', 'arch',
            'expert', 'specialist', 'kıdemli', 'uzman', 'baş', 'süpervizör'
        ],
        'Mid-Level': [
            'developer', 'engineer', 'analyst', 'consultant', 'coordinator',
            'geliştirici', 'mühendis', 'koordinatör', 'sorumlu', 'temsilci'
        ],
        'Junior': [
            'junior', 'jr.', 'jr ', 'entry', 'trainee', 'intern', 'assistant',
            'stajyer', 'asistan', 'yardımcı', 'giriş seviye'
        ],
        'Manager': [
            'manager', 'müdür', 'yönetici', 'supervisor', 'team lead',
            'project manager', 'product manager', 'proje yöneticisi'
        ]
    }
    
    # Check patterns in priority order
    for level, patterns in seniority_patterns.items():
        if any(pattern in title_lower for pattern in patterns):
            return level
    
    return 'Mid-Level'  # Default assumption

# Apply seniority extraction
df['title_seniority_level'] = df['title'].apply(extract_seniority_level)
seniority_dist = df['title_seniority_level'].value_counts()

print('📊 SENIORITY LEVEL DISTRIBUTION:')
for level, count in seniority_dist.items():
    percentage = count / len(df) * 100
    print(f'• {level}: {count:,} ({percentage:.1f}%)')

print('\n📋 SENIORITY EXAMPLES:')
for level in ['Executive', 'Senior', 'Manager', 'Mid-Level', 'Junior']:
    examples = df[df['title_seniority_level'] == level]['title'].head(3).tolist()
    if examples:
        print(f'{level}: {examples}')

# =============================================================================
# 2. DEPARTMENT/FUNCTION EXTRACTION
# =============================================================================
print('\n\n🏢 2. DEPARTMENT/FUNCTION EXTRACTION')
print('-'*60)

def extract_department(title):
    """Extract department/function from job title"""
    if pd.isna(title):
        return 'Unknown'
    
    title_lower = str(title).lower()
    
    department_patterns = {
        'Technology': [
            'developer', 'engineer', 'programmer', 'architect', 'devops',
            'software', 'tech', 'it', 'system', 'data', 'ai', 'ml',
            'geliştirici', 'mühendis', 'yazılım', 'teknoloji', 'bilişim'
        ],
        'Sales': [
            'sales', 'sell', 'business development', 'account', 'revenue',
            'satış', 'pazarlama', 'iş geliştirme', 'hesap', 'müşteri'
        ],
        'Marketing': [
            'marketing', 'brand', 'digital', 'social media', 'content',
            'seo', 'sem', 'advertising', 'promotion', 'campaign',
            'pazarlama', 'marka', 'dijital', 'sosyal medya', 'içerik'
        ],
        'Human Resources': [
            'hr', 'human resources', 'recruiter', 'talent', 'people',
            'recruitment', 'hiring', 'workforce', 'employee',
            'insan kaynakları', 'işe alım', 'personel', 'çalışan'
        ],
        'Finance': [
            'finance', 'accounting', 'controller', 'treasury', 'audit',
            'financial', 'budget', 'cost', 'investment', 'risk',
            'finans', 'muhasebe', 'mali', 'bütçe', 'yatırım'
        ],
        'Operations': [
            'operations', 'supply chain', 'logistics', 'procurement',
            'quality', 'production', 'manufacturing', 'facility',
            'operasyon', 'tedarik', 'lojistik', 'kalite', 'üretim'
        ],
        'Consulting': [
            'consultant', 'advisory', 'strategy', 'transformation',
            'implementation', 'solution', 'specialist', 'expert',
            'danışman', 'strateji', 'çözüm', 'uzman', 'specialist'
        ],
        'Project Management': [
            'project manager', 'program manager', 'scrum master',
            'product manager', 'delivery', 'implementation',
            'proje yöneticisi', 'ürün yöneticisi', 'teslimat'
        ]
    }
    
    # Check patterns and return first match
    for dept, patterns in department_patterns.items():
        if any(pattern in title_lower for pattern in patterns):
            return dept
    
    return 'Other'

# Apply department extraction
df['title_department'] = df['title'].apply(extract_department)
department_dist = df['title_department'].value_counts()

print('📊 DEPARTMENT DISTRIBUTION:')
for dept, count in department_dist.items():
    percentage = count / len(df) * 100
    print(f'• {dept}: {count:,} ({percentage:.1f}%)')

# =============================================================================
# 3. SKILLS & TECHNOLOGY EXTRACTION
# =============================================================================
print('\n\n💻 3. SKILLS & TECHNOLOGY EXTRACTION')
print('-'*60)

def extract_tech_skills(title):
    """Extract technology skills from job title"""
    if pd.isna(title):
        return []
    
    title_lower = str(title).lower()
    
    tech_skills = {
        'Programming Languages': [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php',
            'go', 'rust', 'swift', 'kotlin', 'scala', 'ruby', 'perl'
        ],
        'Web Technologies': [
            'react', 'angular', 'vue', 'node', 'express', 'django', 'flask',
            'spring', 'laravel', 'html', 'css', 'sass', 'bootstrap'
        ],
        'Databases': [
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'oracle', 'sqlite', 'cassandra', 'dynamodb'
        ],
        'Cloud & DevOps': [
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'terraform', 'ansible', 'chef', 'puppet', 'ci/cd', 'devops'
        ],
        'Data & AI': [
            'machine learning', 'deep learning', 'ai', 'data science',
            'analytics', 'tableau', 'power bi', 'spark', 'hadoop', 'kafka'
        ],
        'Mobile': [
            'ios', 'android', 'react native', 'flutter', 'xamarin', 'unity'
        ],
        'Enterprise': [
            'sap', 'salesforce', 'sharepoint', 'dynamics', 'workday', 'jira'
        ]
    }
    
    found_skills = []
    for category, skills in tech_skills.items():
        for skill in skills:
            if skill in title_lower:
                found_skills.append(skill)
    
    return found_skills

# Apply tech skills extraction
df['title_tech_skills'] = df['title'].apply(extract_tech_skills)
df['title_tech_count'] = df['title_tech_skills'].apply(len)

print('📊 TECHNOLOGY SKILLS ANALYSIS:')
print(f'• Titles with tech skills: {(df["title_tech_count"] > 0).sum():,} ({(df["title_tech_count"] > 0).mean()*100:.1f}%)')
print(f'• Average tech skills per title: {df["title_tech_count"].mean():.1f}')
print(f'• Max tech skills in one title: {df["title_tech_count"].max()}')

# Most common tech skills
all_tech_skills = []
for skills_list in df['title_tech_skills']:
    all_tech_skills.extend(skills_list)

tech_skill_counts = Counter(all_tech_skills)
print(f'\n📋 TOP 15 TECHNOLOGY SKILLS IN TITLES:')
for i, (skill, count) in enumerate(tech_skill_counts.most_common(15), 1):
    print(f'{i:2d}. {skill}: {count} mentions')

# =============================================================================
# 4. TITLE COMPLEXITY & QUALITY SCORING
# =============================================================================
print('\n\n📈 4. TITLE COMPLEXITY & QUALITY SCORING')
print('-'*60)

def calculate_title_complexity(title):
    """Calculate complexity score for job title"""
    if pd.isna(title):
        return 0
    
    title = str(title)
    
    # Complexity factors
    word_count = len(title.split())
    char_count = len(title)
    unique_words = len(set(title.lower().split()))
    
    # Technical term count
    tech_terms = ['developer', 'engineer', 'analyst', 'specialist', 'consultant',
                  'manager', 'director', 'lead', 'senior', 'principal']
    tech_count = sum(1 for term in tech_terms if term in title.lower())
    
    # Parentheses and special formatting
    special_formatting = title.count('(') + title.count('[') + title.count('-')
    
    # Complexity score (0-10)
    complexity = min(10, (
        word_count * 0.5 +
        (char_count / 10) * 0.3 +
        (unique_words / word_count if word_count > 0 else 0) * 2 +
        tech_count * 0.8 +
        special_formatting * 0.3
    ))
    
    return round(complexity, 1)

def calculate_title_quality(title):
    """Calculate quality score for job title"""
    if pd.isna(title):
        return 0
    
    title = str(title)
    
    # Quality factors
    quality_score = 5  # Base score
    
    # Length appropriateness (sweet spot: 20-50 chars)
    length = len(title)
    if 20 <= length <= 50:
        quality_score += 2
    elif 15 <= length <= 60:
        quality_score += 1
    elif length < 10 or length > 80:
        quality_score -= 2
    
    # Word count appropriateness (sweet spot: 2-5 words)
    word_count = len(title.split())
    if 2 <= word_count <= 5:
        quality_score += 2
    elif word_count == 1 or word_count > 8:
        quality_score -= 1
    
    # Professional terms
    professional_terms = ['manager', 'director', 'engineer', 'analyst', 'specialist',
                         'consultant', 'developer', 'lead', 'senior', 'junior']
    if any(term in title.lower() for term in professional_terms):
        quality_score += 1
    
    # Clear hierarchy indicators
    hierarchy_terms = ['senior', 'junior', 'lead', 'principal', 'staff',
                      'manager', 'director', 'head', 'chief']
    if any(term in title.lower() for term in hierarchy_terms):
        quality_score += 1
    
    # Avoid excessive punctuation
    punct_count = sum(title.count(p) for p in '()[]{}/-&')
    if punct_count > 3:
        quality_score -= 1
    
    # Title case quality
    words = title.split()
    if len(words) > 1:
        properly_cased = sum(1 for word in words if word[0].isupper() and len(word) > 3)
        if properly_cased / len(words) > 0.7:
            quality_score += 1
    
    return max(0, min(10, quality_score))

# Apply complexity and quality scoring
df['title_complexity_score'] = df['title'].apply(calculate_title_complexity)
df['title_quality_score'] = df['title'].apply(calculate_title_quality)

print('📊 COMPLEXITY & QUALITY METRICS:')
print(f'• Average complexity: {df["title_complexity_score"].mean():.1f}/10')
print(f'• Average quality: {df["title_quality_score"].mean():.1f}/10')
print(f'• High complexity (>7): {(df["title_complexity_score"] > 7).sum():,} titles')
print(f'• High quality (>7): {(df["title_quality_score"] > 7).sum():,} titles')

print(f'\n📋 COMPLEXITY DISTRIBUTION:')
complexity_bins = pd.cut(df['title_complexity_score'], bins=[0, 3, 5, 7, 10], 
                        labels=['Low', 'Medium', 'High', 'Very High'])
print(complexity_bins.value_counts())

print(f'\n📋 QUALITY DISTRIBUTION:')
quality_bins = pd.cut(df['title_quality_score'], bins=[0, 4, 6, 8, 10], 
                     labels=['Poor', 'Fair', 'Good', 'Excellent'])
print(quality_bins.value_counts())

# =============================================================================
# 5. LANGUAGE DETECTION
# =============================================================================
print('\n\n🌍 5. LANGUAGE DETECTION IN TITLES')
print('-'*60)

def detect_title_language(title):
    """Detect primary language of job title"""
    if pd.isna(title):
        return 'Unknown'
    
    title_lower = str(title).lower()
    
    # Turkish indicators
    turkish_chars = set('çğıöşü')
    turkish_words = ['müdür', 'mühendis', 'geliştirici', 'uzman', 'danışman', 
                    'sorumlu', 'temsilci', 'koordinatör', 'yönetici', 'asistan',
                    'stajyer', 'satış', 'pazarlama', 'insan', 'kaynakları']
    
    # English indicators
    english_words = ['manager', 'engineer', 'developer', 'analyst', 'specialist',
                    'consultant', 'director', 'lead', 'senior', 'junior',
                    'sales', 'marketing', 'human', 'resources', 'operations']
    
    # Check Turkish
    has_turkish_chars = any(char in title_lower for char in turkish_chars)
    turkish_word_count = sum(1 for word in turkish_words if word in title_lower)
    
    # Check English
    english_word_count = sum(1 for word in english_words if word in title_lower)
    
    # Decision logic
    if has_turkish_chars or turkish_word_count >= 2:
        return 'Turkish'
    elif english_word_count >= 1:
        return 'English'
    elif turkish_word_count > 0:
        return 'Turkish'
    else:
        return 'Mixed/Other'

# Apply language detection
df['title_language'] = df['title'].apply(detect_title_language)
language_dist = df['title_language'].value_counts()

print('📊 LANGUAGE DISTRIBUTION:')
for lang, count in language_dist.items():
    percentage = count / len(df) * 100
    print(f'• {lang}: {count:,} ({percentage:.1f}%)')

# =============================================================================
# 6. RECOMMENDATIONS SUMMARY
# =============================================================================
print('\n\n📋 6. ADVANCED FEATURE ENGINEERING RECOMMENDATIONS')
print('-'*60)

print('🎯 IMPLEMENTED FEATURES:')
print('• title_seniority_level: Executive/Senior/Manager/Mid-Level/Junior')
print('• title_department: Technology/Sales/Marketing/HR/Finance/Operations/etc.')
print('• title_tech_skills: List of technology skills mentioned')
print('• title_tech_count: Number of tech skills (0-N)')
print('• title_complexity_score: Complexity rating (0-10)')
print('• title_quality_score: Quality rating (0-10)')
print('• title_language: Turkish/English/Mixed')

print('\n🚀 ADDITIONAL RECOMMENDATIONS:')
print('1. 📊 CATEGORICAL ENCODING:')
print('   • One-hot encode seniority levels for ML models')
print('   • Label encode departments with frequency weighting')
print('   • Create binary flags for top tech skills')

print('\n2. 🎯 TEXT SIMILARITY FEATURES:')
print('   • Calculate similarity with standardizedTitle')
print('   • Create title-to-skills alignment score')
print('   • Develop title uniqueness score within company')

print('\n3. 📈 BUSINESS INTELLIGENCE:')
print('   • Create salary prediction features from title')
print('   • Industry alignment score based on title keywords')
print('   • Remote work compatibility score')

print('\n4. 🔍 ADVANCED NLP:')
print('   • TF-IDF vectorization for title clustering')
print('   • Word embeddings for semantic similarity')
print('   • N-gram analysis for common title patterns')

print('\n5. 📊 VALIDATION & MONITORING:')
print('   • Cross-validate extracted features with other columns')
print('   • Monitor feature stability over time')
print('   • A/B test feature importance in models')

# Save enhanced dataset
enhanced_filename = 'linkedin_jobs_dataset_title_enhanced.csv'
df.to_csv(enhanced_filename, index=False)

print(f'\n💾 ENHANCED DATASET SAVED: {enhanced_filename}')
print(f'📊 NEW FEATURES ADDED: 7 title-based features')
print(f'🎯 READY FOR: Machine Learning, Classification, Clustering')

print('\n' + '='*80)
print('TITLE ADVANCED FEATURE ENGINEERING COMPLETED')
print('✅ SENIORITY LEVELS EXTRACTED')
print('✅ DEPARTMENTS CLASSIFIED')  
print('✅ TECH SKILLS IDENTIFIED')
print('✅ COMPLEXITY & QUALITY SCORED')
print('✅ LANGUAGE DETECTED')
print('='*80) 