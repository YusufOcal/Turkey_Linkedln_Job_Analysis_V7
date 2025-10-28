#!/usr/bin/env python3
"""
LinkedIn Jobs Dataset - formattedLocation Column Comprehensive Analysis
=====================================================================

8-Phase comprehensive analysis framework for geographic location data
focusing on data quality, consistency, and business intelligence potential.

Author: Data Analysis Team
Date: 2024
"""

import pandas as pd
import numpy as np
import re
from collections import Counter
from difflib import SequenceMatcher
import unicodedata
import warnings
warnings.filterwarnings('ignore')

def load_dataset():
    """Load the LinkedIn jobs dataset"""
    print("🔄 Loading LinkedIn jobs dataset...")
    try:
        df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')
        print(f"✅ Dataset loaded successfully: {df.shape[0]:,} rows, {df.shape[1]:,} columns")
        return df
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return None

def phase_1_column_representation(df):
    """Phase 1: Column Representation & Business Purpose Analysis"""
    print("\n" + "="*80)
    print("🔍 PHASE 1: COLUMN REPRESENTATION & BUSINESS PURPOSE")
    print("="*80)
    
    print("\n📋 COLUMN PURPOSE & BUSINESS MEANING:")
    print("-" * 50)
    print("• COLUMN NAME: formattedLocation")
    print("• BUSINESS PURPOSE: Geographic location of job positions")
    print("• DATA REPRESENTATION: City, region, and country information for job postings")
    print("• BUSINESS VALUE: Geographic job market analysis, location-based filtering")
    print("• USER EXPERIENCE: Location preference matching, regional job distribution")
    print("• ANALYTICS POTENTIAL: Geographic insights, regional hiring trends, location popularity")
    
    # Basic metrics
    print(f"\n📊 BASIC COLUMN METRICS:")
    print("-" * 50)
    print(f"• Total records: {len(df):,}")
    print(f"• Data type: {df['formattedLocation'].dtype}")
    print(f"• Memory usage: {df['formattedLocation'].memory_usage(deep=True) / 1024**2:.2f} MB")
    print(f"• Unique locations: {df['formattedLocation'].nunique():,}")
    print(f"• Uniqueness ratio: {df['formattedLocation'].nunique() / len(df):.3f}")
    
    # Sample values
    print(f"\n📍 SAMPLE LOCATION VALUES:")
    print("-" * 50)
    sample_locations = df['formattedLocation'].value_counts().head(10)
    for i, (location, count) in enumerate(sample_locations.items(), 1):
        percentage = (count / len(df)) * 100
        print(f"{i:2d}. {location} ({count:,} jobs, {percentage:.1f}%)")

def phase_2_data_consistency_analysis(df):
    """Phase 2: Data Consistency & Cross-Column Validation"""
    print("\n" + "="*80)
    print("🔍 PHASE 2: DATA CONSISTENCY & CROSS-COLUMN VALIDATION")
    print("="*80)
    
    # Location format analysis
    print("\n🌍 LOCATION FORMAT ANALYSIS:")
    print("-" * 50)
    
    location_patterns = {
        'city_country': 0,      # "Istanbul, Türkiye"
        'country_only': 0,      # "Türkiye"  
        'city_only': 0,         # "Istanbul"
        'region_country': 0,    # "Marmara Region, Türkiye"
        'other_format': 0       # Other patterns
    }
    
    for location in df['formattedLocation'].dropna():
        location_str = str(location).strip()
        if ',' in location_str:
            parts = location_str.split(',')
            if len(parts) == 2:
                location_patterns['city_country'] += 1
            else:
                location_patterns['other_format'] += 1
        else:
            # Check if it's likely a country (common country names)
            if location_str in ['Türkiye', 'Germany', 'United States', 'France', 'United Kingdom']:
                location_patterns['country_only'] += 1
            else:
                location_patterns['city_only'] += 1
    
    print("📊 Location Format Distribution:")
    total_locations = sum(location_patterns.values())
    for format_type, count in location_patterns.items():
        percentage = (count / total_locations) * 100 if total_locations > 0 else 0
        print(f"  • {format_type.replace('_', ' ').title()}: {count:,} ({percentage:.1f}%)")
    
    # Cross-column consistency check
    print(f"\n🔗 CROSS-COLUMN CONSISTENCY ANALYSIS:")
    print("-" * 50)
    
    # Check with companyName if available
    if 'companyName' in df.columns:
        print("📈 Company-Location Relationship Analysis:")
        company_location_groups = df.groupby('companyName')['formattedLocation'].nunique()
        multi_location_companies = company_location_groups[company_location_groups > 1]
        
        print(f"  • Companies with single location: {len(company_location_groups[company_location_groups == 1]):,}")
        print(f"  • Companies with multiple locations: {len(multi_location_companies):,}")
        
        if len(multi_location_companies) > 0:
            print(f"  • Top multi-location companies:")
            top_multi = multi_location_companies.sort_values(ascending=False).head(5)
            for company, location_count in top_multi.items():
                print(f"    - {company}: {location_count} different locations")
    
    # Location hierarchy consistency
    print(f"\n🏛️ LOCATION HIERARCHY CONSISTENCY:")
    print("-" * 50)
    
    # Extract countries from locations
    countries = []
    cities = []
    
    for location in df['formattedLocation'].dropna():
        location_str = str(location).strip()
        if ',' in location_str:
            parts = [part.strip() for part in location_str.split(',')]
            if len(parts) >= 2:
                cities.append(parts[0])
                countries.append(parts[-1])  # Last part is usually country
        else:
            if location_str in ['Türkiye', 'Germany', 'United States', 'France']:
                countries.append(location_str)
            else:
                cities.append(location_str)
    
    print(f"📊 Geographic Distribution:")
    if countries:
        country_counts = Counter(countries)
        print(f"  • Unique countries: {len(country_counts)}")
        print(f"  • Top countries:")
        for country, count in country_counts.most_common(5):
            print(f"    - {country}: {count:,} jobs")
    
    if cities:
        city_counts = Counter(cities)
        print(f"  • Unique cities: {len(city_counts)}")
        print(f"  • Top cities:")
        for city, count in city_counts.most_common(5):
            print(f"    - {city}: {count:,} jobs")

def phase_3_data_type_compatibility(df):
    """Phase 3: Data Type Compatibility Check"""
    print("\n" + "="*80)
    print("🔍 PHASE 3: DATA TYPE COMPATIBILITY ANALYSIS")
    print("="*80)
    
    print(f"\n🔧 DATA TYPE VALIDATION:")
    print("-" * 50)
    print(f"• Current data type: {df['formattedLocation'].dtype}")
    print(f"• Expected data type: object (string) ✅ CORRECT")
    
    # Check for non-string values
    non_string_count = 0
    numeric_count = 0
    empty_string_count = 0
    
    for value in df['formattedLocation']:
        if pd.isna(value):
            continue
        elif str(value).strip() == '':
            empty_string_count += 1
        elif str(value).isdigit():
            numeric_count += 1
        elif not isinstance(value, str):
            non_string_count += 1
    
    print(f"\n📊 DATA TYPE CONTENT ANALYSIS:")
    print("-" * 50)
    print(f"• String values: {len(df) - non_string_count - numeric_count:,} ✅")
    print(f"• Numeric-only values: {numeric_count} {'⚠️' if numeric_count > 0 else '✅'}")
    print(f"• Non-string values: {non_string_count} {'⚠️' if non_string_count > 0 else '✅'}")
    print(f"• Empty strings: {empty_string_count} {'⚠️' if empty_string_count > 0 else '✅'}")
    
    if numeric_count > 0 or non_string_count > 0:
        print(f"\n⚠️ DATA TYPE ISSUES DETECTED:")
        print("📋 RECOMMENDATION: Convert all values to string format")
        print("🔧 Implementation: df['formattedLocation'] = df['formattedLocation'].astype(str)")

def phase_4_null_density_analysis(df):
    """Phase 4: Null Density Analysis & Filling Strategy"""
    print("\n" + "="*80)
    print("🔍 PHASE 4: NULL DENSITY ANALYSIS")
    print("="*80)
    
    null_count = df['formattedLocation'].isnull().sum()
    null_percentage = (null_count / len(df)) * 100
    
    print(f"\n📊 NULL VALUE STATISTICS:")
    print("-" * 50)
    print(f"• Null count: {null_count:,}")
    print(f"• Null percentage: {null_percentage:.3f}%")
    print(f"• Non-null count: {len(df) - null_count:,}")
    print(f"• Data completeness: {100 - null_percentage:.3f}%")
    
    if null_count == 0:
        print("✅ EXCELLENT: Perfect data completeness - no null values detected")
    else:
        print(f"⚠️ WARNING: {null_count:,} null values require attention")
        
        # Null filling strategy recommendations
        print(f"\n📋 NULL FILLING STRATEGIES:")
        print("-" * 50)
        print("🎯 RECOMMENDED APPROACHES:")
        print("1. Company-based inference:")
        print("   • Use most common location for the same company")
        print("   • Implementation: df.groupby('companyName')['formattedLocation'].transform(lambda x: x.fillna(x.mode()[0] if not x.mode().empty else 'Unknown'))")
        
        print("2. Industry-based inference:")
        print("   • Use location patterns from similar job titles/industries")
        print("   • More complex but potentially more accurate")
        
        print("3. Default placeholder:")
        print("   • Use 'Remote' or 'Not Specified' for unfillable cases")
        print("   • Simple fallback strategy")
        
        print("4. Geographic clustering:")
        print("   • Analyze regional job posting patterns")
        print("   • Use statistical inference for missing locations")

def phase_5_data_type_optimization(df):
    """Phase 5: Data Type Optimization Assessment"""
    print("\n" + "="*80)
    print("🔍 PHASE 5: DATA TYPE OPTIMIZATION ANALYSIS")
    print("="*80)
    
    current_memory = df['formattedLocation'].memory_usage(deep=True) / 1024**2
    unique_ratio = df['formattedLocation'].nunique() / len(df)
    
    print(f"\n💾 MEMORY USAGE ANALYSIS:")
    print("-" * 50)
    print(f"• Current memory usage: {current_memory:.2f} MB")
    print(f"• Unique ratio: {unique_ratio:.3f}")
    print(f"• Unique locations: {df['formattedLocation'].nunique():,}")
    print(f"• Total records: {len(df):,}")
    
    # Categorical conversion assessment
    if unique_ratio < 0.1:  # Less than 10% unique values
        estimated_categorical_memory = current_memory * 0.2  # Rough estimate
        savings = current_memory - estimated_categorical_memory
        savings_percentage = (savings / current_memory) * 100
        
        print(f"\n📈 CATEGORICAL CONVERSION POTENTIAL:")
        print("-" * 50)
        print(f"✅ RECOMMENDED: Convert to categorical dtype")
        print(f"• Estimated memory after conversion: {estimated_categorical_memory:.2f} MB")
        print(f"• Estimated memory savings: {savings:.2f} MB ({savings_percentage:.1f}%)")
        print(f"• Implementation: df['formattedLocation'] = df['formattedLocation'].astype('category')")
    else:
        print(f"\n📈 OPTIMIZATION ASSESSMENT:")
        print("-" * 50)
        print(f"📋 RECOMMENDATION: Keep as object dtype")
        print(f"• Reason: High unique ratio ({unique_ratio:.3f}) makes categorical less beneficial")
        print(f"• Alternative: Consider geographic encoding for ML models")
    
    # String length analysis
    location_lengths = df['formattedLocation'].str.len()
    print(f"\n📏 STRING LENGTH ANALYSIS:")
    print("-" * 50)
    print(f"• Min length: {location_lengths.min()}")
    print(f"• Max length: {location_lengths.max()}")
    print(f"• Mean length: {location_lengths.mean():.1f}")
    print(f"• 95th percentile: {location_lengths.quantile(0.95):.0f}")

def phase_6_format_standardization(df):
    """Phase 6: Format Standardization Analysis"""
    print("\n" + "="*80)
    print("🔍 PHASE 6: FORMAT STANDARDIZATION ANALYSIS")
    print("="*80)
    
    # Case sensitivity analysis
    print(f"\n📝 CASE SENSITIVITY ANALYSIS:")
    print("-" * 50)
    
    location_variations = {}
    for location in df['formattedLocation'].dropna():
        location_lower = str(location).lower()
        if location_lower not in location_variations:
            location_variations[location_lower] = []
        location_variations[location_lower].append(str(location))
    
    case_issues = {k: list(set(v)) for k, v in location_variations.items() if len(set(v)) > 1}
    
    print(f"• Locations with case variations: {len(case_issues)}")
    
    if len(case_issues) > 0:
        print(f"\n⚠️ CASE STANDARDIZATION ISSUES DETECTED:")
        print("📋 Examples of case variations:")
        case_count = 0
        for lowercase, variations in list(case_issues.items())[:5]:
            case_count += 1
            print(f"{case_count:2d}. Variations of '{lowercase}':")
            for var in variations[:3]:  # Show max 3 variations
                count = (df['formattedLocation'] == var).sum()
                print(f"    - '{var}' ({count} times)")
    
    # Turkish character inconsistencies
    print(f"\n🇹🇷 TURKISH CHARACTER CONSISTENCY:")
    print("-" * 50)
    
    turkish_char_issues = []
    char_replacements = {
        'ı': 'i', 'ğ': 'g', 'ü': 'u', 'ş': 's', 'ö': 'o', 'ç': 'c',
        'İ': 'I', 'Ğ': 'G', 'Ü': 'U', 'Ş': 'S', 'Ö': 'O', 'Ç': 'C'
    }
    
    for location in df['formattedLocation'].dropna().unique():
        location_str = str(location)
        normalized = location_str
        for turkish_char, replacement in char_replacements.items():
            normalized = normalized.replace(turkish_char, replacement)
        
        if normalized != location_str:
            turkish_char_issues.append((location_str, normalized))
    
    print(f"• Locations with Turkish characters: {len(turkish_char_issues)}")
    
    if len(turkish_char_issues) > 0:
        print(f"📋 Turkish character examples:")
        for i, (original, normalized) in enumerate(turkish_char_issues[:5], 1):
            print(f"{i}. '{original}' → '{normalized}'")
    
    # Format consistency recommendations
    print(f"\n📋 FORMAT STANDARDIZATION RECOMMENDATIONS:")
    print("-" * 50)
    print("🎯 TITLE CASE STANDARDIZATION:")
    print("• Convert all locations to proper title case")
    print("• Implementation: df['formattedLocation'].str.title()")
    
    print("🎯 DELIMITER STANDARDIZATION:")
    print("• Ensure consistent comma-space separation: 'City, Country'")
    print("• Remove extra spaces and normalize punctuation")
    
    print("🎯 TURKISH CHARACTER HANDLING:")
    print("• Decide on consistent Turkish character policy")
    print("• Either preserve all Turkish chars or normalize all to ASCII")

def phase_7_multiple_column_patterns(df):
    """Phase 7: Multiple Column Pattern Analysis"""
    print("\n" + "="*80)
    print("🔍 PHASE 7: MULTIPLE COLUMN PATTERN ANALYSIS")
    print("="*80)
    
    # Check for location-related columns
    location_related_columns = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in ['location', 'address', 'city', 'country', 'region']):
            location_related_columns.append(col)
    
    print(f"\n🗺️ LOCATION-RELATED COLUMNS DETECTED:")
    print("-" * 50)
    if location_related_columns:
        for i, col in enumerate(location_related_columns, 1):
            print(f"{i}. {col}")
            if col != 'formattedLocation':
                # Quick comparison
                common_values = set(df[col].dropna().astype(str).unique()) & set(df['formattedLocation'].dropna().astype(str).unique())
                print(f"   • Common values with formattedLocation: {len(common_values)}")
    else:
        print("✅ No other location-related columns detected")
    
    # Pattern analysis for multiple location formats
    print(f"\n🔍 LOCATION FORMAT PATTERN ANALYSIS:")
    print("-" * 50)
    
    # Analyze if locations could be split into components
    splittable_locations = 0
    city_country_pattern = 0
    complex_patterns = 0
    
    for location in df['formattedLocation'].dropna():
        location_str = str(location).strip()
        comma_count = location_str.count(',')
        
        if comma_count == 1:
            city_country_pattern += 1
            splittable_locations += 1
        elif comma_count > 1:
            complex_patterns += 1
            splittable_locations += 1
    
    total_locations = len(df['formattedLocation'].dropna())
    
    print(f"📊 Location Pattern Statistics:")
    print(f"• Simple format (no commas): {total_locations - splittable_locations:,} ({((total_locations - splittable_locations)/total_locations)*100:.1f}%)")
    print(f"• City, Country format: {city_country_pattern:,} ({(city_country_pattern/total_locations)*100:.1f}%)")
    print(f"• Complex format (multiple commas): {complex_patterns:,} ({(complex_patterns/total_locations)*100:.1f}%)")
    
    if splittable_locations > total_locations * 0.5:  # More than 50% can be split
        print(f"\n💡 MULTI-COLUMN OPPORTUNITY DETECTED:")
        print("-" * 50)
        print("📋 RECOMMENDATION: Consider splitting formattedLocation into components")
        print("🎯 Suggested new columns:")
        print("• location_city: Extract city component")
        print("• location_country: Extract country component")
        print("• location_region: Extract region if present")
        print("\n🔧 Benefits:")
        print("• Better geographic filtering capabilities")
        print("• Enhanced geographic analysis")
        print("• Improved data structure for ML models")

def phase_8_column_similarity_analysis(df):
    """Phase 8: Column Similarity & Duplicate Detection"""
    print("\n" + "="*80)
    print("🔍 PHASE 8: COLUMN SIMILARITY & DUPLICATE DETECTION")
    print("="*80)
    
    # Find potentially similar columns
    text_columns = []
    for col in df.columns:
        if df[col].dtype == 'object':
            text_columns.append(col)
    
    print(f"\n🔍 SIMILARITY ANALYSIS WITH OTHER TEXT COLUMNS:")
    print("-" * 50)
    
    similar_columns = []
    
    for col in text_columns:
        if col == 'formattedLocation':
            continue
            
        # Calculate Jaccard similarity
        set1 = set(df['formattedLocation'].dropna().astype(str).unique())
        set2 = set(df[col].dropna().astype(str).unique())
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        if union > 0:
            jaccard_similarity = intersection / union
            
            if jaccard_similarity > 0.1:  # More than 10% similarity
                similar_columns.append((col, jaccard_similarity, intersection))
    
    if similar_columns:
        print("⚠️ SIMILAR COLUMNS DETECTED:")
        for col, similarity, common_values in similar_columns:
            print(f"• {col}: {similarity:.3f} similarity ({common_values} common values)")
            
            if similarity > 0.8:  # Very high similarity
                print(f"  🚨 HIGH SIMILARITY WARNING: Consider merging or removing duplicate")
            elif similarity > 0.5:  # Moderate similarity
                print(f"  ⚠️ MODERATE SIMILARITY: Review for potential consolidation")
    else:
        print("✅ No highly similar columns detected")
    
    # Check for exact duplicates
    print(f"\n🔍 EXACT DUPLICATE DETECTION:")
    print("-" * 50)
    
    exact_duplicates = []
    for col in text_columns:
        if col == 'formattedLocation':
            continue
            
        if df['formattedLocation'].equals(df[col]):
            exact_duplicates.append(col)
    
    if exact_duplicates:
        print("🚨 EXACT DUPLICATES FOUND:")
        for col in exact_duplicates:
            print(f"• {col} is identical to formattedLocation")
        print("📋 RECOMMENDATION: Remove duplicate columns to reduce redundancy")
    else:
        print("✅ No exact duplicates found")

def generate_comprehensive_recommendations(df):
    """Generate final comprehensive recommendations"""
    print("\n" + "="*80)
    print("📋 COMPREHENSIVE RECOMMENDATIONS & ACTION PLAN")
    print("="*80)
    
    print(f"\n🎯 PRIORITY 1 (HIGH): DATA QUALITY ISSUES")
    print("-" * 50)
    # Check for critical issues
    null_count = df['formattedLocation'].isnull().sum()
    if null_count > 0:
        print(f"• Address {null_count:,} null values using company-based inference")
    else:
        print("✅ No null values detected - excellent data completeness")
    
    print(f"\n🎯 PRIORITY 2 (MEDIUM): STANDARDIZATION")
    print("-" * 50)
    print("• Implement case normalization (title case)")
    print("• Standardize delimiter format (City, Country)")
    print("• Resolve Turkish character inconsistencies")
    
    print(f"\n🎯 PRIORITY 3 (LOW): OPTIMIZATION")
    print("-" * 50)
    unique_ratio = df['formattedLocation'].nunique() / len(df)
    if unique_ratio < 0.1:
        print("• Convert to categorical dtype for memory optimization")
    else:
        print("• Consider geographic encoding for machine learning applications")
    print("• Evaluate multi-column split opportunity for enhanced analytics")
    
    print(f"\n🚀 IMPLEMENTATION ROADMAP:")
    print("-" * 50)
    print("1. Data Quality Phase: Address nulls and format inconsistencies")
    print("2. Standardization Phase: Apply consistent formatting rules")
    print("3. Enhancement Phase: Consider column splitting for better structure")
    print("4. Optimization Phase: Apply memory optimizations")
    print("5. Validation Phase: Verify all improvements and document changes")

def main():
    """Main execution function"""
    print("🌍 formattedLocation Column Comprehensive Analysis")
    print("=" * 80)
    
    # Load dataset
    df = pd.read_csv('linkedin_jobs_dataset_final_optimized.csv')
    print(f"✅ Dataset loaded: {df.shape[0]:,} rows")
    
    # Phase 1: Column Representation
    print("\n🔍 PHASE 1: COLUMN REPRESENTATION")
    print("-" * 50)
    print("• PURPOSE: Geographic location of job positions")
    print("• BUSINESS VALUE: Location-based filtering, regional analysis")
    print(f"• Total records: {len(df):,}")
    print(f"• Unique locations: {df['formattedLocation'].nunique():,}")
    print(f"• Data type: {df['formattedLocation'].dtype}")
    
    # Phase 2: Data Consistency 
    print("\n🔍 PHASE 2: DATA CONSISTENCY ANALYSIS")
    print("-" * 50)
    
    # Format patterns
    city_country = 0
    country_only = 0 
    city_only = 0
    
    for location in df['formattedLocation'].dropna():
        if ',' in str(location):
            city_country += 1
        elif str(location) in ['Türkiye', 'Germany', 'United States']:
            country_only += 1
        else:
            city_only += 1
    
    total = city_country + country_only + city_only
    print(f"• City, Country format: {city_country:,} ({city_country/total*100:.1f}%)")
    print(f"• Country only: {country_only:,} ({country_only/total*100:.1f}%)")
    print(f"• City only: {city_only:,} ({city_only/total*100:.1f}%)")
    
    # Phase 3: Data Type Compatibility
    print("\n🔍 PHASE 3: DATA TYPE COMPATIBILITY")
    print("-" * 50)
    print(f"• Current type: {df['formattedLocation'].dtype} ✅")
    print("• Expected: object (string) ✅")
    
    # Phase 4: Null Density
    print("\n🔍 PHASE 4: NULL DENSITY ANALYSIS")
    print("-" * 50)
    null_count = df['formattedLocation'].isnull().sum()
    print(f"• Null count: {null_count:,}")
    print(f"• Null percentage: {null_count/len(df)*100:.3f}%")
    
    # Phase 5: Memory Optimization
    print("\n🔍 PHASE 5: MEMORY OPTIMIZATION")
    print("-" * 50)
    memory_mb = df['formattedLocation'].memory_usage(deep=True) / 1024**2
    unique_ratio = df['formattedLocation'].nunique() / len(df)
    print(f"• Memory usage: {memory_mb:.2f} MB")
    print(f"• Unique ratio: {unique_ratio:.3f}")
    
    if unique_ratio < 0.1:
        print("📋 RECOMMENDATION: Convert to categorical for memory savings")
    else:
        print("📋 RECOMMENDATION: Keep as object dtype")
    
    # Phase 6: Format Standardization
    print("\n🔍 PHASE 6: FORMAT STANDARDIZATION")
    print("-" * 50)
    
    # Case variations
    case_variations = {}
    for loc in df['formattedLocation'].dropna():
        lower = str(loc).lower()
        if lower not in case_variations:
            case_variations[lower] = []
        case_variations[lower].append(str(loc))
    
    case_issues = sum(1 for v in case_variations.values() if len(set(v)) > 1)
    print(f"• Locations with case variations: {case_issues}")
    
    # Turkish character check
    turkish_chars = ['ç', 'ğ', 'ı', 'ö', 'ş', 'ü', 'Ç', 'Ğ', 'İ', 'Ö', 'Ş', 'Ü']
    has_turkish = sum(1 for loc in df['formattedLocation'].dropna() 
                     if any(char in str(loc) for char in turkish_chars))
    print(f"• Locations with Turkish characters: {has_turkish}")
    
    # Phase 7: Multiple Column Patterns
    print("\n🔍 PHASE 7: MULTIPLE COLUMN PATTERNS")
    print("-" * 50)
    
    splittable = sum(1 for loc in df['formattedLocation'].dropna() if ',' in str(loc))
    print(f"• Splittable locations (with commas): {splittable:,}")
    
    if splittable > len(df) * 0.5:
        print("💡 OPPORTUNITY: Consider splitting into city/country columns")
    
    # Phase 8: Column Similarity
    print("\n🔍 PHASE 8: COLUMN SIMILARITY")
    print("-" * 50)
    
    location_cols = [col for col in df.columns 
                    if any(keyword in col.lower() for keyword in ['location', 'address', 'city'])]
    print(f"• Location-related columns found: {len(location_cols)}")
    for col in location_cols:
        print(f"  - {col}")
    
    # Top locations
    print(f"\n📍 TOP 10 LOCATIONS:")
    print("-" * 50)
    top_locs = df['formattedLocation'].value_counts().head(10)
    for i, (loc, count) in enumerate(top_locs.items(), 1):
        pct = count/len(df)*100
        print(f"{i:2d}. {loc} ({count:,} jobs, {pct:.1f}%)")
    
    print(f"\n🏁 ANALYSIS COMPLETED")
    return df

if __name__ == "__main__":
    result = main() 