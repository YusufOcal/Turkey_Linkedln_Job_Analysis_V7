import pandas as pd
import numpy as np
import re

# Enhanced dataset'i oku
df = pd.read_csv('linkedin_jobs_dataset_title_enhanced.csv')

print('='*80)
print('TITLE - 3 SIMPLE FEATURES ONLY')
print('='*80)

print(f'📊 STARTING STATE:')
print(f'• Total records: {len(df):,}')
print(f'• Current columns: {len(df.columns)}')

# =============================================================================
# 1. SENIORITY LEVEL (1 SÜTUN)
# =============================================================================
print('\n\n🎯 1. SENIORITY LEVEL EXTRACTION')
print('-'*60)

def extract_seniority_level(title):
    """Extract seniority level from job title"""
    if pd.isna(title):
        return 'Mid-Level'
    
    title_lower = str(title).lower()
    
    # Priority sırasına göre kontrol et
    if any(term in title_lower for term in ['ceo', 'cto', 'cfo', 'coo', 'chief', 'president', 'vp', 'vice president', 'director', 'head of', 'genel müdür', 'başkan']):
        return 'Executive'
    elif any(term in title_lower for term in ['senior', 'sr.', 'sr ', 'lead', 'principal', 'staff', 'kıdemli', 'uzman', 'baş']):
        return 'Senior'
    elif any(term in title_lower for term in ['manager', 'müdür', 'yönetici', 'supervisor', 'team lead']):
        return 'Manager'
    elif any(term in title_lower for term in ['junior', 'jr.', 'jr ', 'entry', 'trainee', 'intern', 'stajyer', 'asistan']):
        return 'Junior'
    else:
        return 'Mid-Level'

# Apply seniority extraction
df['title_seniority'] = df['title'].apply(extract_seniority_level)

print('📊 SENIORITY LEVEL DISTRIBUTION:')
seniority_dist = df['title_seniority'].value_counts()
for level, count in seniority_dist.items():
    percentage = count / len(df) * 100
    print(f'• {level}: {count:,} ({percentage:.1f}%)')

# =============================================================================
# 2. SKILLS CATEGORY (1 SÜTUN - DETAYLI KATEGORİ)
# =============================================================================
print('\n\n🔧 2. SKILLS CATEGORY EXTRACTION')
print('-'*60)

def extract_skills_category(skills_string):
    """Extract dominant skills category from skills_consolidated"""
    if pd.isna(skills_string) or not isinstance(skills_string, str):
        return 'No Skills'
    
    skills = [skill.strip().lower() for skill in skills_string.split(',')]
    
    # Detaylı kategoriler
    categories = {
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
        'Database & Systems': [
            'sql', 'mongodb', 'postgresql', 'mysql', 'database', 'api', 'rest', 'graphql',
            'system administration', 'database management', 'server management'
        ],
        'Design & Creative': [
            'design', 'ui/ux', 'graphic design', 'web design', 'visual design', 'branding',
            'adobe', 'photoshop', 'illustrator', 'figma', 'sketch', 'wireframing', 'prototyping'
        ],
        'Business & Management': [
            'project management', 'business analysis', 'strategic planning', 'market research',
            'sales', 'marketing', 'customer service', 'business development', 'consulting',
            'agile', 'scrum', 'kanban', 'leadership', 'management'
        ],
        'Finance & Accounting': [
            'financial analysis', 'budgeting', 'accounting', 'finance', 'audit',
            'risk management', 'investment', 'banking', 'financial modeling'
        ],
        'Communication & Languages': [
            'communication', 'english', 'turkish', 'german', 'french', 'spanish',
            'presentation', 'writing', 'translation', 'negotiation', 'public speaking'
        ],
        'Technical Skills': [
            'technical', 'engineering', 'automation', 'testing', 'quality assurance',
            'troubleshooting', 'maintenance', 'installation', 'configuration'
        ]
    }
    
    # Her kategorideki skill sayısını say
    category_scores = {}
    for category, patterns in categories.items():
        score = sum(1 for skill in skills for pattern in patterns if pattern in skill)
        category_scores[category] = score
    
    # En yüksek skora sahip kategoriyi döndür
    if category_scores:
        dominant_category = max(category_scores.keys(), key=lambda k: category_scores[k])
        if category_scores[dominant_category] > 0:
            return dominant_category
    
    return 'Other Skills'

# Apply skills categorization
df['title_skills_category'] = df['skills_consolidated'].apply(extract_skills_category)

print('📊 SKILLS CATEGORY DISTRIBUTION:')
skills_dist = df['title_skills_category'].value_counts()
for category, count in skills_dist.items():
    percentage = count / len(df) * 100
    print(f'• {category}: {count:,} ({percentage:.1f}%)')

# =============================================================================
# 3. LANGUAGE DETECTION (1 SÜTUN - 36_.MD ALGORİTMASI)
# =============================================================================
print('\n\n🌍 3. LANGUAGE DETECTION (36_.MD ALGORITHM)')
print('-'*60)

def detect_language_36md(text):
    """Advanced 11-language detection system from 36_.md"""
    if pd.isna(text) or not isinstance(text, str) or not text.strip():
        return 'Unknown'
    
    text = str(text).strip()
    
    # Language patterns with character-based and word-based scoring
    language_patterns = {
        'TR': {
            'chars': 'çğıöşüÇĞIİÖŞÜ',
            'keywords': [
                'müdür', 'mühendis', 'geliştirici', 'uzman', 'danışman', 'sorumlu',
                'temsilci', 'koordinatör', 'yönetici', 'asistan', 'stajyer',
                'satış', 'pazarlama', 'insan', 'kaynakları', 'işletme', 'teknoloji',
                'yazılım', 'bilişim', 'proje', 'sistem', 'çözüm', 'hizmet'
            ]
        },
        'EN': {
            'chars': '',  
            'keywords': [
                'manager', 'engineer', 'developer', 'analyst', 'specialist', 'consultant',
                'director', 'lead', 'senior', 'junior', 'sales', 'marketing',
                'human', 'resources', 'business', 'technology', 'software', 'project',
                'system', 'solution', 'service', 'operations', 'finance', 'data'
            ]
        },
        'DE': {
            'chars': 'äöüßÄÖÜ',
            'keywords': [
                'manager', 'ingenieur', 'entwickler', 'analytiker', 'spezialist',
                'berater', 'direktor', 'leiter', 'senior', 'verkauf', 'marketing'
            ]
        },
        'FR': {
            'chars': 'àâäéèêëïîôöùûüÿç',
            'keywords': [
                'directeur', 'ingénieur', 'développeur', 'analyste', 'spécialiste',
                'consultant', 'responsable', 'senior', 'ventes', 'marketing'
            ]
        },
        'ES': {
            'chars': 'áéíóúñü¿¡',
            'keywords': [
                'gerente', 'ingeniero', 'desarrollador', 'analista', 'especialista',
                'consultor', 'director', 'senior', 'ventas', 'marketing'
            ]
        },
        'IT': {
            'chars': 'àèéìíîòóù',
            'keywords': [
                'direttore', 'ingegnere', 'sviluppatore', 'analista', 'specialista',
                'consulente', 'responsabile', 'senior', 'vendite', 'marketing'
            ]
        },
        'RU': {
            'chars': 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
            'keywords': [
                'менеджер', 'инженер', 'разработчик', 'аналитик', 'специалист'
            ]
        },
        'AR': {
            'chars': 'ابتثجحخدذرزسشصضطظعغفقكلمنهوي',
            'keywords': ['مدير', 'مهندس', 'محلل', 'أخصائي', 'استشاري']
        },
        'ZH': {
            'chars': '一丁七万三上下不与丢两严',  
            'keywords': ['经理', '工程师', '开发', '分析师', '专家', '顾问']
        },
        'PT': {
            'chars': 'áâãàéêíóôõúç',
            'keywords': [
                'gerente', 'engenheiro', 'desenvolvedor', 'analista', 'especialista'
            ]
        },
        'PL': {
            'chars': 'ąćęłńóśźż',
            'keywords': [
                'menedżer', 'inżynier', 'deweloper', 'analityk', 'specjalista'
            ]
        }
    }
    
    scores = {}
    text_lower = text.lower()
    total_chars = len(text)
    
    for lang, patterns in language_patterns.items():
        score = 0
        
        # Character-based scoring
        if patterns['chars']:
            lang_chars_count = sum(1 for char in text if char in patterns['chars'])
            char_score = (lang_chars_count / total_chars) * 100 if total_chars > 0 else 0
            score += char_score
        
        # Word-based scoring  
        keyword_matches = sum(1 for keyword in patterns['keywords'] if keyword in text_lower)
        word_score = keyword_matches * 2
        score += word_score
        
        scores[lang] = score
    
    # Find language with highest score
    if scores:
        best_lang = max(scores.keys(), key=lambda k: scores[k])
        best_score = scores[best_lang]
        
        # Confidence threshold: minimum 2 points required
        if best_score >= 2:
            return best_lang
    
    return 'Other'

# Apply language detection
df['title_language'] = df['title'].apply(detect_language_36md)

print('📊 LANGUAGE DETECTION RESULTS:')
lang_dist = df['title_language'].value_counts()
for lang, count in lang_dist.items():
    percentage = count / len(df) * 100
    lang_name = {
        'TR': 'Turkish', 'EN': 'English', 'DE': 'German', 'FR': 'French',
        'ES': 'Spanish', 'IT': 'Italian', 'RU': 'Russian', 'AR': 'Arabic',
        'ZH': 'Chinese', 'PT': 'Portuguese', 'PL': 'Polish', 'Other': 'Other/Unknown'
    }.get(lang, lang)
    print(f'• {lang_name}: {count:,} ({percentage:.1f}%)')

# =============================================================================
# 4. SAVE SIMPLE VERSION
# =============================================================================
print(f'\n\n📊 SIMPLE FEATURES SUMMARY')
print('-'*60)

# Remove unnecessary columns and keep only the 3 new ones
columns_to_keep = [col for col in df.columns if not col.startswith(('title_seniority_level', 'title_department', 'title_tech_skills', 'title_tech_count', 'title_complexity_score', 'title_quality_score', 'title_language_advanced'))]

# Keep only original columns + our 3 new features
final_columns = [col for col in df.columns if col in columns_to_keep or col in ['title_seniority', 'title_skills_category', 'title_language']]

df_simple = df[final_columns].copy()

print(f'✅ SUCCESSFULLY ADDED 3 FEATURES:')
print(f'1. title_seniority: Seniority level classification')
print(f'2. title_skills_category: Dominant skills category') 
print(f'3. title_language: Language detection (36_.md algorithm)')

print(f'\n📊 FINAL DATASET STATUS:')
print(f'• Total records: {len(df_simple):,}')
print(f'• Total columns: {len(df_simple.columns)}')
print(f'• New title features: 3 (as requested)')

# Save simple version
simple_filename = 'linkedin_jobs_dataset_title_simple.csv'
df_simple.to_csv(simple_filename, index=False)

print(f'\n💾 SIMPLE DATASET SAVED: {simple_filename}')
print(f'🎯 CONTAINS EXACTLY 3 NEW TITLE FEATURES')

print('\n' + '='*80)
print('TITLE SIMPLE FEATURES COMPLETED')
print('✅ SENIORITY LEVEL: 1 column')
print('✅ SKILLS CATEGORY: 1 column') 
print('✅ LANGUAGE DETECTION: 1 column')
print('✅ TOTAL: 3 columns (as requested)')
print('='*80) 