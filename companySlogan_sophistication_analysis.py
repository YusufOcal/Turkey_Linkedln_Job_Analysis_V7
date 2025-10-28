import pandas as pd
import numpy as np
import re
from collections import Counter

def analyze_slogan_sophistication():
    """Company slogan sophistication levels detailed analysis"""
    
    print("🎭 COMPANY SLOGAN SOPHISTICATION LEVELS ANALYSIS")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    col_name = 'company/companySlogan'
    
    # Veri durumu
    total_rows = len(df)
    not_null_count = df[col_name].notna().sum()
    null_count = df[col_name].isna().sum()
    
    print(f"📊 VERİ DURUMU:")
    print(f"   • Toplam kayıt: {total_rows:,}")
    print(f"   • Mevcut slogan: {not_null_count:,} (%{(not_null_count/total_rows)*100:.1f})")
    print(f"   • Eksik slogan: {null_count:,} (%{(null_count/total_rows)*100:.1f})")
    print("="*70)
    
    # SOPHISTICATION DETAILED ANALYSIS
    print(f"\n🎭 SLOGAN SOPHISTICATION LEVELS - DETAILED BREAKDOWN")
    print("-"*70)
    
    sophistication_data = []
    complexity_metrics = {
        'word_count': [],
        'char_count': [],
        'unique_words': [],
        'punctuation_count': [],
        'capitalized_words': []
    }
    
    # Define sophistication categories with examples
    sophistication_levels = {
        'Simple': {'count': 0, 'examples': [], 'criteria': '≤3 words, ≤20 chars'},
        'Medium': {'count': 0, 'examples': [], 'criteria': '4-7 words, 21-50 chars'},
        'Complex': {'count': 0, 'examples': [], 'criteria': '>7 words, >50 chars'},
        'Professional': {'count': 0, 'examples': [], 'criteria': 'Has punctuation, proper capitalization'},
        'Creative': {'count': 0, 'examples': [], 'criteria': 'Unique words, metaphors, creative language'}
    }
    
    # Business sophistication indicators
    business_sophistication_indicators = {
        'Corporate': ['corporation', 'enterprise', 'global', 'international', 'worldwide'],
        'Tech-Savvy': ['digital', 'ai', 'technology', 'platform', 'cloud', 'data'],
        'Modern': ['future', 'next', 'tomorrow', 'innovation', 'transform'],
        'Human-Centered': ['people', 'human', 'talent', 'experience', 'care'],
        'Action-Oriented': ['drive', 'create', 'build', 'deliver', 'achieve']
    }
    
    business_sophistication_counts = {key: 0 for key in business_sophistication_indicators}
    
    for value in df[col_name].dropna():
        str_value = str(value)
        words = str_value.split()
        
        # Basic metrics
        word_count = len(words)
        char_count = len(str_value)
        unique_word_count = len(set(word.lower() for word in words))
        punctuation_count = len(re.findall(r'[.!?,:;-]', str_value))
        capitalized_words = sum(1 for word in words if word[0].isupper() and len(word) > 1)
        
        complexity_metrics['word_count'].append(word_count)
        complexity_metrics['char_count'].append(char_count)
        complexity_metrics['unique_words'].append(unique_word_count)
        complexity_metrics['punctuation_count'].append(punctuation_count)
        complexity_metrics['capitalized_words'].append(capitalized_words)
        
        # Sophistication categorization with examples
        if word_count <= 3 and char_count <= 20:
            sophistication_levels['Simple']['count'] += 1
            if len(sophistication_levels['Simple']['examples']) < 3:
                sophistication_levels['Simple']['examples'].append(str_value)
        elif word_count <= 7 and char_count <= 50:
            sophistication_levels['Medium']['count'] += 1
            if len(sophistication_levels['Medium']['examples']) < 3:
                sophistication_levels['Medium']['examples'].append(str_value)
        else:
            sophistication_levels['Complex']['count'] += 1
            if len(sophistication_levels['Complex']['examples']) < 3:
                sophistication_levels['Complex']['examples'].append(str_value)
        
        # Professional indicators
        if punctuation_count > 0 and capitalized_words >= 2:
            sophistication_levels['Professional']['count'] += 1
            if len(sophistication_levels['Professional']['examples']) < 3:
                sophistication_levels['Professional']['examples'].append(str_value)
        
        # Creative indicators (high unique word ratio)
        if word_count > 0 and unique_word_count / word_count > 0.8 and word_count >= 5:
            sophistication_levels['Creative']['count'] += 1
            if len(sophistication_levels['Creative']['examples']) < 3:
                sophistication_levels['Creative']['examples'].append(str_value)
        
        # Business sophistication analysis
        str_lower = str_value.lower()
        for category, keywords in business_sophistication_indicators.items():
            if any(keyword in str_lower for keyword in keywords):
                business_sophistication_counts[category] += 1
    
    # Display detailed sophistication analysis
    print(f"📊 SLOGAN COMPLEXITY METRICS:")
    print(f"   • Average words: {np.mean(complexity_metrics['word_count']):.1f}")
    print(f"   • Average characters: {np.mean(complexity_metrics['char_count']):.1f}")
    print(f"   • Average unique words: {np.mean(complexity_metrics['unique_words']):.1f}")
    print(f"   • Average punctuation: {np.mean(complexity_metrics['punctuation_count']):.1f}")
    print(f"   • Average capitalized words: {np.mean(complexity_metrics['capitalized_words']):.1f}")
    
    print(f"\n🎭 SOPHISTICATION LEVEL BREAKDOWN:")
    total_analyzed = sum(level['count'] for level in sophistication_levels.values())
    
    for level_name, level_data in sophistication_levels.items():
        count = level_data['count']
        if count > 0:
            percentage = (count / not_null_count) * 100
            print(f"\n   🏷️  {level_name.upper()}: {count} slogans (%{percentage:.1f})")
            print(f"      📋 Criteria: {level_data['criteria']}")
            if level_data['examples']:
                print(f"      💡 Examples:")
                for i, example in enumerate(level_data['examples'][:3], 1):
                    print(f"         {i}. \"{example}\"")
    
    print(f"\n🏢 BUSINESS SOPHISTICATION THEMES:")
    for theme, count in sorted(business_sophistication_counts.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            percentage = (count / not_null_count) * 100
            print(f"   • {theme}: {count} companies (%{percentage:.1f})")
    
    # Length distribution analysis
    print(f"\n📏 SLOGAN LENGTH DISTRIBUTION:")
    length_ranges = {
        'Very Short (1-10 chars)': sum(1 for x in complexity_metrics['char_count'] if x <= 10),
        'Short (11-30 chars)': sum(1 for x in complexity_metrics['char_count'] if 11 <= x <= 30),
        'Medium (31-60 chars)': sum(1 for x in complexity_metrics['char_count'] if 31 <= x <= 60),
        'Long (61-90 chars)': sum(1 for x in complexity_metrics['char_count'] if 61 <= x <= 90),
        'Very Long (90+ chars)': sum(1 for x in complexity_metrics['char_count'] if x > 90)
    }
    
    for length_range, count in length_ranges.items():
        if count > 0:
            percentage = (count / not_null_count) * 100
            print(f"   • {length_range}: {count} (%{percentage:.1f})")
    
    print("="*70)
    
    return df

def create_boolean_slogan_column():
    """Boolean column oluştur ve original column'u sil"""
    
    print(f"\n🔧 BOOLEAN COLUMN CREATION & CLEANUP")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    
    col_name = 'company/companySlogan'
    new_col_name = 'has_companySlogan'
    
    # Boolean column oluştur
    df[new_col_name] = df[col_name].notna()
    
    # Counts
    true_count = df[new_col_name].sum()
    false_count = (~df[new_col_name]).sum()
    
    print(f"✅ Boolean column '{new_col_name}' created:")
    print(f"   • True (has slogan): {true_count:,}")
    print(f"   • False (no slogan): {false_count:,}")
    
    # Original column'u sil
    df = df.drop(columns=[col_name])
    print(f"🗑️  Original column '{col_name}' deleted")
    
    # Dataset kaydet
    output_file = 'linkedin_jobs_dataset_final_cleaned.csv'
    df.to_csv(output_file, index=False)
    
    print(f"💾 Dataset saved:")
    print(f"   • File: {output_file}")
    print(f"   • Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"   • New column: {new_col_name} (boolean)")
    print(f"   • Removed column: {col_name}")
    
    # File size
    import os
    file_size = os.path.getsize(output_file) / (1024*1024)
    print(f"   • File size: {file_size:.2f} MB")
    
    print("="*70)
    print("✅ PROCESS COMPLETED SUCCESSFULLY!")
    
    return df

if __name__ == "__main__":
    # Run sophistication analysis
    df = analyze_slogan_sophistication()
    
    # Create boolean column and delete original
    df_final = create_boolean_slogan_column() 