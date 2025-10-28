import pandas as pd
import numpy as np
import re
from collections import Counter

def main():
    print("🌍 Location Fixes & Analysis (NO COLUMN DELETION)")
    print("=" * 80)
    
    # Load dataset
    df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')
    print(f"✅ Dataset loaded: {df.shape[0]:,} rows, {df.shape[1]:,} columns")
    
    # 1. ONLY ANALYZE location columns (NO DELETION)
    print("\n🗺️ LOCATION COLUMNS ANALYSIS")
    print("-" * 50)
    
    location_columns = []
    keywords = ['location', 'address', 'city', 'country', 'region', 'locality', 'postal']
    
    for col in df.columns:
        if any(keyword in col.lower() for keyword in keywords):
            location_columns.append(col)
    
    print(f"Found {len(location_columns)} location columns:")
    redundant_candidates = []
    
    for i, col in enumerate(location_columns, 1):
        null_pct = df[col].isnull().sum() / len(df) * 100
        unique = df[col].nunique()
        print(f"{i:2d}. {col} (null: {null_pct:.1f}%, unique: {unique:,})")
        
        if null_pct > 90:
            redundant_candidates.append(col)
    
    # 2. Fix duplication errors (ONLY THIS WAS REQUESTED)
    print("\n🚨 DUPLICATION ERROR DETECTION & FIX")
    print("-" * 50)
    
    fix_candidates = {}
    
    for location in df['formattedLocation'].dropna():
        location_str = str(location).strip()
        
        if ',' in location_str:
            parts = [part.strip() for part in location_str.split(',')]
            
            if len(parts) >= 3 and parts[0] == parts[1]:
                suggested_fix = f"{parts[0]}, {parts[2]}"
                fix_candidates[location_str] = suggested_fix
    
    print(f"Duplication errors found: {len(fix_candidates)}")
    
    df_fixed = df.copy()
    changes_made = 0
    
    if fix_candidates:
        print("\nApplying duplication fixes:")
        for original, fixed in fix_candidates.items():
            mask = df_fixed['formattedLocation'] == original
            affected = mask.sum()
            if affected > 0:
                df_fixed.loc[mask, 'formattedLocation'] = fixed
                changes_made += affected
                print(f"✅ '{original}' → '{fixed}' ({affected:,} records)")
    
    # 3. Multilingual analysis (AS REQUESTED)
    print("\n🌐 MULTILINGUAL PATTERN ANALYSIS")
    print("-" * 50)
    
    turkish_chars = ['ç', 'ğ', 'ı', 'ö', 'ş', 'ü', 'Ç', 'Ğ', 'İ', 'Ö', 'Ş', 'Ü']
    regional_codes = ['EMEA', 'MENA', 'APAC', 'Middle East']
    
    patterns = {
        'turkish': 0,
        'regional': 0, 
        'english': 0,
        'other': 0
    }
    
    for location in df_fixed['formattedLocation'].dropna():
        location_str = str(location)
        
        if any(char in location_str for char in turkish_chars):
            patterns['turkish'] += 1
        elif any(code in location_str for code in regional_codes):
            patterns['regional'] += 1
        elif ',' in location_str:
            patterns['english'] += 1
        else:
            patterns['other'] += 1
    
    total = sum(patterns.values())
    for pattern, count in patterns.items():
        pct = count / total * 100 if total > 0 else 0
        print(f"• {pattern.title()}: {count:,} ({pct:.1f}%)")
    
    # 4. Format standardization (AS REQUESTED)
    print("\n🔧 FORMAT STANDARDIZATION")
    print("-" * 50)
    
    def standardize_format(location):
        if pd.isna(location):
            return location
        
        location_str = str(location).strip()
        location_str = re.sub(r'\s+', ' ', location_str)  # Remove extra spaces
        location_str = re.sub(r'\s*,\s*', ', ', location_str)  # Fix comma spacing
        location_str = location_str.title()  # Title case
        
        return location_str
    
    original_locs = df_fixed['formattedLocation'].copy()
    df_fixed['formattedLocation'] = df_fixed['formattedLocation'].apply(standardize_format)
    format_changes = (original_locs != df_fixed['formattedLocation']).sum()
    
    print(f"✅ Format standardization applied: {format_changes:,} records")
    
    # 5. Memory optimization (SAFE OPTIMIZATION)
    print("\n💾 MEMORY OPTIMIZATION")
    print("-" * 50)
    
    original_memory = df_fixed['formattedLocation'].memory_usage(deep=True) / 1024**2
    df_fixed['formattedLocation'] = df_fixed['formattedLocation'].astype('category')
    optimized_memory = df_fixed['formattedLocation'].memory_usage(deep=True) / 1024**2
    
    memory_savings = original_memory - optimized_memory
    print(f"✅ Memory: {original_memory:.2f} MB → {optimized_memory:.2f} MB")
    print(f"✅ Savings: {memory_savings:.2f} MB ({memory_savings/original_memory*100:.1f}%)")
    
    # 6. RECOMMENDATIONS ONLY (NO ACTION TAKEN)
    print("\n💡 COLUMN CONSOLIDATION RECOMMENDATIONS")
    print("-" * 50)
    print("⚠️  NOTE: NO COLUMNS WERE DELETED - ONLY RECOMMENDATIONS BELOW")
    print()
    
    if redundant_candidates:
        print("🗑️  REDUNDANT COLUMN CANDIDATES FOR DELETION:")
        for col in redundant_candidates:
            null_pct = df[col].isnull().sum() / len(df) * 100
            print(f"  - {col} ({null_pct:.1f}% null)")
        print(f"  📋 RECOMMENDATION: Consider removing these {len(redundant_candidates)} columns")
        print()
    
    # Analyze column similarities
    print("🔍 COLUMN SIMILARITY ANALYSIS:")
    similar_pairs = []
    
    for i, col1 in enumerate(location_columns):
        for col2 in location_columns[i+1:]:
            # Quick overlap check
            set1 = set(df[col1].dropna().astype(str))
            set2 = set(df[col2].dropna().astype(str))
            if len(set1) > 0 and len(set2) > 0:
                overlap = len(set1.intersection(set2))
                if overlap > 0:
                    similarity = overlap / len(set1.union(set2))
                    if similarity > 0.3:
                        similar_pairs.append((col1, col2, similarity, overlap))
    
    if similar_pairs:
        print("  Similar column pairs found:")
        for col1, col2, sim, overlap in similar_pairs:
            print(f"  - {col1} ↔ {col2} ({sim:.1%} similarity, {overlap} common values)")
        print(f"  📋 RECOMMENDATION: Review these pairs for potential consolidation")
    else:
        print("  ✅ No significant column overlaps detected")
    
    print(f"\n🎯 STRATEGIC RECOMMENDATIONS:")
    print("-" * 50)
    print("1. KEEP ALL COLUMNS for now (need user approval for deletions)")
    print("2. PRIORITY: Review redundant candidates manually")
    print("3. CONSIDER: Consolidating similar pairs if business logic allows")
    print("4. MAINTAIN: Current structure until consolidation strategy approved")
    
    # 7. Save ONLY the fixed dataset (NO COLUMN CHANGES)
    print(f"\n💾 SAVING FIXED DATASET")
    print("-" * 50)
    
    output_filename = 'linkedin_jobs_dataset_location_fixed_only.csv'
    df_fixed.to_csv(output_filename, index=False)
    print(f"✅ Saved: {output_filename}")
    print(f"✅ IMPORTANT: Original column structure preserved!")
    print(f"✅ Shape: {df_fixed.shape[0]:,} rows, {df_fixed.shape[1]:,} columns (SAME as original)")
    
    # 8. Show results
    print(f"\n📍 TOP 10 LOCATIONS (AFTER FIXES ONLY):")
    print("-" * 50)
    top_locs = df_fixed['formattedLocation'].value_counts().head(10)
    for i, (loc, count) in enumerate(top_locs.items(), 1):
        pct = count/len(df_fixed)*100
        print(f"{i:2d}. {loc} ({count:,} jobs, {pct:.1f}%)")
    
    print(f"\n📋 SUMMARY OF CHANGES MADE:")
    print("-" * 50)
    print(f"✅ Duplication fixes: {len(fix_candidates)} patterns")
    print(f"✅ Records modified: {changes_made + format_changes:,}")
    print(f"✅ Memory optimized: {memory_savings:.2f} MB saved")
    print(f"❌ Columns removed: 0 (AS REQUESTED)")
    print(f"✅ Original structure: PRESERVED")
    
    print(f"\n💭 WHAT DO YOU WANT TO DO WITH COLUMN RECOMMENDATIONS?")
    print("-" * 60)
    print("OPTIONS:")
    print("1. Delete redundant columns (>90% null)?")
    print("2. Consolidate similar columns?") 
    print("3. Keep all columns as-is?")
    print("4. Manual review first?")
    
    return df_fixed

if __name__ == "__main__":
    result = main() 