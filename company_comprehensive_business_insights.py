#!/usr/bin/env python3
"""
LinkedIn Jobs Dataset - Company Business Insights Analysis
Comprehensive analysis covering:
1. Company Popularity Ranking
2. Geographic Distribution Analysis  
3. Market Share Analysis
4. Company Size vs Following
5. Posting Frequency Behavior
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load the dataset and prepare it for analysis"""
    print("📊 Loading LinkedIn Jobs Dataset...")
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset loaded: {len(df):,} rows, {len(df.columns)} columns")
    
    # Check if followingState column exists
    following_col = 'company/followingState/entityUrn'
    if following_col not in df.columns:
        print(f"❌ Column '{following_col}' not found!")
        print(f"Available company columns: {[col for col in df.columns if 'company' in col.lower()]}")
        return None
    
    return df

def analyze_company_popularity(df):
    """1. COMPANY POPULARITY RANKING - Comprehensive Analysis"""
    print("\n" + "="*60)
    print("🏆 1. COMPANY POPULARITY RANKING ANALYSIS")
    print("="*60)
    
    following_col = 'company/followingState/entityUrn'
    company_name_col = 'company/name'
    
    # Filter non-null following data
    valid_following = df[df[following_col].notna()].copy()
    print(f"📈 Valid following data: {len(valid_following):,} records ({len(valid_following)/len(df)*100:.1f}%)")
    
    # Company popularity by job postings count
    company_popularity = valid_following[company_name_col].value_counts()
    
    print(f"\n📊 TOP 20 MOST POPULAR COMPANIES (by job postings):")
    print("-" * 70)
    
    total_jobs = len(valid_following)
    cumulative_share = 0
    
    for i, (company, count) in enumerate(company_popularity.head(20).items(), 1):
        market_share = (count / total_jobs) * 100
        cumulative_share += market_share
        print(f"{i:2d}. {company[:40]:<40} | {count:4d} jobs | {market_share:5.2f}% | Cum: {cumulative_share:5.2f}%")
    
    # Market concentration analysis
    print(f"\n📈 MARKET CONCENTRATION ANALYSIS:")
    print("-" * 50)
    top_5_share = (company_popularity.head(5).sum() / total_jobs) * 100
    top_10_share = (company_popularity.head(10).sum() / total_jobs) * 100
    top_20_share = (company_popularity.head(20).sum() / total_jobs) * 100
    
    print(f"🔸 Top 5 companies control:  {top_5_share:.1f}% of all job postings")
    print(f"🔸 Top 10 companies control: {top_10_share:.1f}% of all job postings")  
    print(f"🔸 Top 20 companies control: {top_20_share:.1f}% of all job postings")
    
    # Company distribution statistics
    print(f"\n📊 POPULARITY DISTRIBUTION STATS:")
    print("-" * 40)
    print(f"🔹 Total unique companies: {len(company_popularity):,}")
    print(f"🔹 Average jobs per company: {company_popularity.mean():.1f}")
    print(f"🔹 Median jobs per company: {company_popularity.median():.1f}")
    print(f"🔹 Most active company: {company_popularity.iloc[0]:,} jobs ({company_popularity.index[0]})")
    
    return company_popularity

def analyze_geographic_distribution(df):
    """2. GEOGRAPHIC DISTRIBUTION ANALYSIS"""
    print("\n" + "="*60)
    print("🌍 2. GEOGRAPHIC DISTRIBUTION ANALYSIS")
    print("="*60)
    
    following_col = 'company/followingState/entityUrn'
    valid_following = df[df[following_col].notna()].copy()
    
    # Analyze different location columns
    location_columns = [col for col in df.columns if 'location' in col.lower() or 'country' in col.lower() or 'city' in col.lower()]
    print(f"📍 Available location columns: {location_columns}")
    
    # Use the most comprehensive location column
    if 'country' in df.columns:
        geo_col = 'country'
    elif 'company/locations/0/country' in df.columns:
        geo_col = 'company/locations/0/country'
    elif 'formattedLocation' in df.columns:
        geo_col = 'formattedLocation'
    else:
        geo_col = location_columns[0] if location_columns else None
    
    if geo_col is None:
        print("❌ No location data found!")
        return None
    
    print(f"🎯 Using '{geo_col}' for geographic analysis")
    
    # Geographic distribution of companies with following data
    geo_distribution = valid_following[geo_col].value_counts()
    
    print(f"\n🌍 TOP 15 LOCATIONS (by companies with followers):")
    print("-" * 65)
    
    total_companies = len(valid_following)
    cumulative_share = 0
    
    for i, (location, count) in enumerate(geo_distribution.head(15).items(), 1):
        if pd.isna(location) or location == 'Unknown':
            location_display = "Unknown/Not Specified"
        else:
            location_display = str(location)[:35]
            
        share = (count / total_companies) * 100
        cumulative_share += share
        print(f"{i:2d}. {location_display:<35} | {count:4d} ({share:5.2f}%) | Cum: {cumulative_share:5.2f}%")
    
    # Regional concentration analysis
    print(f"\n📊 GEOGRAPHIC CONCENTRATION:")
    print("-" * 40)
    top_3_locations = geo_distribution.head(3).sum()
    top_5_locations = geo_distribution.head(5).sum()
    
    print(f"🔸 Top 3 locations: {(top_3_locations/total_companies)*100:.1f}% of companies")
    print(f"🔸 Top 5 locations: {(top_5_locations/total_companies)*100:.1f}% of companies")
    print(f"🔸 Geographic diversity: {len(geo_distribution)} unique locations")
    
    return geo_distribution

def analyze_market_share(df):
    """3. MARKET SHARE ANALYSIS - Detailed competitive intelligence"""
    print("\n" + "="*60)
    print("📈 3. MARKET SHARE ANALYSIS")
    print("="*60)
    
    following_col = 'company/followingState/entityUrn'
    company_name_col = 'company/name'
    
    valid_following = df[df[following_col].notna()].copy()
    company_counts = valid_following[company_name_col].value_counts()
    total_market = len(valid_following)
    
    # Market share tiers
    print(f"🏢 MARKET SHARE TIER ANALYSIS:")
    print("-" * 50)
    
    # Define market tiers
    tier_1 = company_counts[company_counts >= 100]  # 100+ jobs
    tier_2 = company_counts[(company_counts >= 50) & (company_counts < 100)]  # 50-99 jobs  
    tier_3 = company_counts[(company_counts >= 20) & (company_counts < 50)]   # 20-49 jobs
    tier_4 = company_counts[(company_counts >= 10) & (company_counts < 20)]   # 10-19 jobs
    tier_5 = company_counts[company_counts < 10]  # <10 jobs
    
    print(f"🥇 TIER 1 (100+ jobs):     {len(tier_1):3d} companies | {tier_1.sum():5,} jobs | {(tier_1.sum()/total_market)*100:5.1f}% market")
    print(f"🥈 TIER 2 (50-99 jobs):    {len(tier_2):3d} companies | {tier_2.sum():5,} jobs | {(tier_2.sum()/total_market)*100:5.1f}% market")
    print(f"🥉 TIER 3 (20-49 jobs):    {len(tier_3):3d} companies | {tier_3.sum():5,} jobs | {(tier_3.sum()/total_market)*100:5.1f}% market")
    print(f"🔹 TIER 4 (10-19 jobs):    {len(tier_4):3d} companies | {tier_4.sum():5,} jobs | {(tier_4.sum()/total_market)*100:5.1f}% market")
    print(f"🔹 TIER 5 (<10 jobs):      {len(tier_5):3d} companies | {tier_5.sum():5,} jobs | {(tier_5.sum()/total_market)*100:5.1f}% market")
    
    # Competitive landscape insights
    print(f"\n🎯 COMPETITIVE LANDSCAPE INSIGHTS:")
    print("-" * 45)
    
    # Market leaders (top 1%)
    top_1_percent = max(1, len(company_counts) // 100)
    market_leaders = company_counts.head(top_1_percent)
    leader_share = (market_leaders.sum() / total_market) * 100
    
    print(f"👑 Market Leaders (Top 1%): {top_1_percent} companies control {leader_share:.1f}% of market")
    
    # Market dominance analysis
    hhi_components = [(count/total_market)**2 for count in company_counts]
    hhi_index = sum(hhi_components) * 10000  # Standard HHI calculation
    
    if hhi_index < 1500:
        market_type = "Highly Competitive"
    elif hhi_index < 2500:
        market_type = "Moderately Concentrated"
    else:
        market_type = "Highly Concentrated"
    
    print(f"📊 Market Concentration (HHI): {hhi_index:.0f} → {market_type}")
    
    # Strategic insights
    print(f"\n💡 STRATEGIC MARKET INSIGHTS:")
    print("-" * 40)
    print(f"🔸 Total companies active: {len(company_counts):,}")
    print(f"🔸 Average jobs per company: {company_counts.mean():.1f}")
    print(f"🔸 Market fragmentation: {len(tier_5)} companies (<10 jobs each)")
    print(f"🔸 Market leaders: {len(tier_1)} companies dominate with {(tier_1.sum()/total_market)*100:.1f}% share")
    
    return {
        'tier_1': tier_1, 'tier_2': tier_2, 'tier_3': tier_3, 
        'tier_4': tier_4, 'tier_5': tier_5, 'hhi_index': hhi_index
    }

def analyze_company_size_vs_following(df):
    """4. COMPANY SIZE VS FOLLOWING - Employee count correlation"""
    print("\n" + "="*60)
    print("👥 4. COMPANY SIZE VS FOLLOWING ANALYSIS")
    print("="*60)
    
    following_col = 'company/followingState/entityUrn'
    company_name_col = 'company/name'
    
    # Look for employee/size related columns
    size_columns = [col for col in df.columns if any(keyword in col.lower() 
                   for keyword in ['employee', 'size', 'staff', 'headcount', 'workforce'])]
    
    print(f"👔 Available company size columns: {size_columns}")
    
    valid_following = df[df[following_col].notna()].copy()
    company_job_counts = valid_following[company_name_col].value_counts()
    
    # If we have explicit size data
    if size_columns:
        size_col = size_columns[0]
        print(f"📊 Using '{size_col}' for company size analysis")
        
        # Analyze size distribution
        size_data = valid_following[size_col].dropna()
        if len(size_data) > 0:
            print(f"\n📈 COMPANY SIZE DISTRIBUTION:")
            print("-" * 40)
            size_dist = size_data.value_counts().head(10)
            for size_category, count in size_dist.items():
                percentage = (count / len(size_data)) * 100
                print(f"{str(size_category)[:30]:<30}: {count:4d} ({percentage:5.1f}%)")
    
    # Indirect size analysis based on job posting frequency
    print(f"\n🎯 COMPANY ACTIVITY LEVEL ANALYSIS (Proxy for Size):")
    print("-" * 55)
    
    # Categorize companies by posting frequency (proxy for size)
    enterprise_level = company_job_counts[company_job_counts >= 50]    # 50+ jobs
    large_companies = company_job_counts[(company_job_counts >= 20) & (company_job_counts < 50)]
    medium_companies = company_job_counts[(company_job_counts >= 5) & (company_job_counts < 20)]
    small_companies = company_job_counts[company_job_counts < 5]
    
    print(f"🏢 Enterprise Level (50+ jobs):  {len(enterprise_level):3d} companies | Avg: {enterprise_level.mean():.1f} jobs")
    print(f"🏭 Large Companies (20-49 jobs): {len(large_companies):3d} companies | Avg: {large_companies.mean():.1f} jobs")
    print(f"🏬 Medium Companies (5-19 jobs): {len(medium_companies):3d} companies | Avg: {medium_companies.mean():.1f} jobs")
    print(f"🏪 Small Companies (<5 jobs):    {len(small_companies):3d} companies | Avg: {small_companies.mean():.1f} jobs")
    
    # Following engagement by company tier
    total_companies = len(company_job_counts)
    print(f"\n📊 FOLLOWING ENGAGEMENT BY TIER:")
    print("-" * 35)
    print(f"🔸 Enterprise tier: {(len(enterprise_level)/total_companies)*100:5.1f}% of companies, {(enterprise_level.sum()/len(valid_following))*100:5.1f}% of jobs")
    print(f"🔸 Large tier:      {(len(large_companies)/total_companies)*100:5.1f}% of companies, {(large_companies.sum()/len(valid_following))*100:5.1f}% of jobs")
    print(f"🔸 Medium tier:     {(len(medium_companies)/total_companies)*100:5.1f}% of companies, {(medium_companies.sum()/len(valid_following))*100:5.1f}% of jobs")
    print(f"🔸 Small tier:      {(len(small_companies)/total_companies)*100:5.1f}% of companies, {(small_companies.sum()/len(valid_following))*100:5.1f}% of jobs")
    
    return {
        'enterprise': enterprise_level,
        'large': large_companies, 
        'medium': medium_companies,
        'small': small_companies
    }

def analyze_posting_frequency_behavior(df):
    """5. POSTING FREQUENCY BEHAVIOR - Recruitment activity patterns"""
    print("\n" + "="*60)
    print("📅 5. POSTING FREQUENCY BEHAVIOR ANALYSIS")
    print("="*60)
    
    following_col = 'company/followingState/entityUrn'
    company_name_col = 'company/name'
    
    valid_following = df[df[following_col].notna()].copy()
    company_posting_freq = valid_following[company_name_col].value_counts()
    
    print(f"📊 RECRUITMENT ACTIVITY CLASSIFICATION:")
    print("-" * 50)
    
    # Define posting frequency categories
    hyper_active = company_posting_freq[company_posting_freq >= 100]     # 100+ jobs
    very_active = company_posting_freq[(company_posting_freq >= 50) & (company_posting_freq < 100)]
    highly_active = company_posting_freq[(company_posting_freq >= 20) & (company_posting_freq < 50)]
    moderately_active = company_posting_freq[(company_posting_freq >= 10) & (company_posting_freq < 20)]
    occasionally_active = company_posting_freq[(company_posting_freq >= 5) & (company_posting_freq < 10)]
    low_activity = company_posting_freq[company_posting_freq < 5]
    
    total_companies = len(company_posting_freq)
    total_jobs = len(valid_following)
    
    categories = [
        ("🔥 Hyper Active (100+ jobs)", hyper_active),
        ("⚡ Very Active (50-99 jobs)", very_active), 
        ("🚀 Highly Active (20-49 jobs)", highly_active),
        ("📈 Moderately Active (10-19 jobs)", moderately_active),
        ("📊 Occasionally Active (5-9 jobs)", occasionally_active),
        ("📉 Low Activity (<5 jobs)", low_activity)
    ]
    
    for category_name, category_data in categories:
        company_count = len(category_data)
        job_count = category_data.sum()
        company_percentage = (company_count / total_companies) * 100
        job_percentage = (job_count / total_jobs) * 100
        avg_jobs = category_data.mean() if len(category_data) > 0 else 0
        
        print(f"{category_name:<35} | {company_count:3d} companies ({company_percentage:4.1f}%) | {job_count:5,} jobs ({job_percentage:4.1f}%) | Avg: {avg_jobs:4.1f}")
    
    # Recruitment behavior insights
    print(f"\n💼 RECRUITMENT BEHAVIOR INSIGHTS:")
    print("-" * 40)
    
    # High-volume recruiters analysis
    high_volume = pd.concat([hyper_active, very_active])
    print(f"🎯 High-Volume Recruiters: {len(high_volume)} companies ({(len(high_volume)/total_companies)*100:.1f}%)")
    print(f"   → Control {(high_volume.sum()/total_jobs)*100:.1f}% of all job postings")
    print(f"   → Average {high_volume.mean():.1f} jobs per company")
    
    # Long-tail analysis
    print(f"📊 Long-tail Market: {len(low_activity)} companies ({(len(low_activity)/total_companies)*100:.1f}%)")
    print(f"   → Only {(low_activity.sum()/total_jobs)*100:.1f}% of total job postings")
    print(f"   → Average {low_activity.mean():.1f} jobs per company")
    
    # Market concentration by activity
    print(f"\n🔍 ACTIVITY-BASED MARKET CONCENTRATION:")
    print("-" * 45)
    cumulative_companies = 0
    cumulative_jobs = 0
    
    for category_name, category_data in categories[:3]:  # Top 3 most active categories
        cumulative_companies += len(category_data)
        cumulative_jobs += category_data.sum()
        cumulative_company_pct = (cumulative_companies / total_companies) * 100
        cumulative_job_pct = (cumulative_jobs / total_jobs) * 100
        
        print(f"Top {cumulative_companies:3d} most active companies: {cumulative_job_pct:5.1f}% of all jobs ({cumulative_company_pct:4.1f}% of companies)")
    
    # Seasonal/Pattern analysis if date columns available
    date_columns = [col for col in df.columns if any(keyword in col.lower() 
                   for keyword in ['date', 'time', 'posted', 'created'])]
    
    if date_columns:
        print(f"\n📅 TEMPORAL POSTING PATTERNS:")
        print("-" * 35)
        print(f"📍 Date columns available: {date_columns[:3]}")  # Show first 3
        print("🔸 Consider temporal analysis for posting frequency trends")
    
    return {
        'hyper_active': hyper_active,
        'very_active': very_active,
        'highly_active': highly_active, 
        'moderately_active': moderately_active,
        'occasionally_active': occasionally_active,
        'low_activity': low_activity
    }

def generate_summary_insights(df, popularity, geo_dist, market_share, size_analysis, posting_behavior):
    """Generate executive summary of all insights"""
    print("\n" + "="*80)
    print("📋 EXECUTIVE SUMMARY - KEY BUSINESS INSIGHTS")
    print("="*80)
    
    following_col = 'company/followingState/entityUrn'
    valid_following = df[df[following_col].notna()]
    total_companies = len(popularity)
    total_jobs = len(valid_following)
    
    print(f"📊 DATASET OVERVIEW:")
    print(f"   • Total job postings analyzed: {total_jobs:,}")
    print(f"   • Total unique companies: {total_companies:,}")
    print(f"   • Average jobs per company: {total_jobs/total_companies:.1f}")
    
    print(f"\n🏆 TOP INSIGHTS:")
    print(f"   1. Market Leader: {popularity.index[0]} ({popularity.iloc[0]:,} jobs, {(popularity.iloc[0]/total_jobs)*100:.1f}% market share)")
    print(f"   2. Geographic Hub: {geo_dist.index[0]} ({geo_dist.iloc[0]:,} companies, {(geo_dist.iloc[0]/len(valid_following))*100:.1f}%)")
    print(f"   3. Market Concentration: Top 10 companies control {(popularity.head(10).sum()/total_jobs)*100:.1f}% of jobs")
    print(f"   4. Hyper-Active Recruiters: {len(posting_behavior['hyper_active'])} companies post 100+ jobs each")
    print(f"   5. Long-tail Market: {len(posting_behavior['low_activity'])} companies ({(len(posting_behavior['low_activity'])/total_companies)*100:.1f}%) post <5 jobs")
    
    print(f"\n💡 STRATEGIC RECOMMENDATIONS:")
    print(f"   🎯 Target high-volume recruiters for partnership opportunities")
    print(f"   🌍 Focus on {geo_dist.index[0]} market for maximum reach")
    print(f"   📈 Leverage market concentration for competitive intelligence")
    print(f"   🤝 Support long-tail companies with recruitment solutions")
    print(f"   📊 Monitor top-tier companies for market trend indicators")

def main():
    """Main execution function"""
    print("🚀 LinkedIn Jobs Dataset - Company Business Insights Analysis")
    print("=" * 80)
    
    # Load data
    df = load_and_prepare_data()
    if df is None:
        return
    
    # Execute all 5 analyses
    try:
        # 1. Company Popularity Ranking
        popularity = analyze_company_popularity(df)
        
        # 2. Geographic Distribution Analysis
        geo_distribution = analyze_geographic_distribution(df)
        
        # 3. Market Share Analysis  
        market_analysis = analyze_market_share(df)
        
        # 4. Company Size vs Following
        size_analysis = analyze_company_size_vs_following(df)
        
        # 5. Posting Frequency Behavior
        posting_behavior = analyze_posting_frequency_behavior(df)
        
        # Generate comprehensive summary
        generate_summary_insights(df, popularity, geo_distribution, market_analysis, size_analysis, posting_behavior)
        
        print(f"\n✅ All 5 business insights analyses completed successfully!")
        print(f"📈 Ready to delete main column: company/followingState/entityUrn")
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 