import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

def analyze_followingState_insights():
    """followingState sütunundan çıkarılabilecek business insights analizi"""
    
    print("💡 FOLLOWINGSTATE BUSINESS INSIGHTS OPPORTUNITIES")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    following_col = 'company/followingState/entityUrn'
    company_id_col = 'companyId'
    
    # Veri durumu
    total_rows = len(df)
    following_count = df[following_col].notna().sum()
    
    print(f"📊 Following data coverage: {following_count:,} (%{(following_count/total_rows)*100:.1f})")
    print("="*70)
    
    # INSIGHT 1: COMPANY POPULARITY RANKING
    print(f"\n🏆 INSIGHT 1: COMPANY POPULARITY RANKING")
    print("-"*60)
    print(f"💡 Concept: Which companies are most followed by job seekers?")
    
    if following_count > 0 and company_id_col in df.columns:
        # Company popularity based on following frequency
        company_following_counts = df[company_id_col].value_counts()
        
        print(f"\n📊 TOP 15 MOST POPULAR COMPANIES (by job posting frequency):")
        for i, (company_id, job_count) in enumerate(company_following_counts.head(15).items(), 1):
            # Get company name
            company_name = df[df[company_id_col] == company_id]['company/name'].iloc[0] if 'company/name' in df.columns else 'Unknown'
            # Calculate market share
            market_share = (job_count / following_count) * 100
            print(f"   {i:2d}. {company_name[:35]:<35} | {job_count:3d} jobs | %{market_share:.1f} market share")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Company brand strength measurement")
        print(f"   • Employer branding benchmark")
        print(f"   • Market dominance analysis")
        print(f"   • Competition analysis")
    
    # INSIGHT 2: USER INTEREST PROFILING
    print(f"\n👤 INSIGHT 2: USER INTEREST PROFILING")
    print("-"*60)
    print(f"💡 Concept: What types of companies do users follow?")
    
    if 'company/industry' in df.columns:
        # Industry interest analysis
        industry_following = df.groupby('company/industry').agg({
            company_id_col: 'count',
            'company/name': 'nunique'
        }).round(2)
        industry_following.columns = ['total_jobs', 'unique_companies']
        industry_following['avg_jobs_per_company'] = (industry_following['total_jobs'] / industry_following['unique_companies']).round(1)
        industry_following = industry_following.sort_values('total_jobs', ascending=False)
        
        print(f"\n📊 TOP INDUSTRIES BY USER FOLLOWING BEHAVIOR:")
        for i, (industry, row) in enumerate(industry_following.head(10).iterrows(), 1):
            print(f"   {i:2d}. {industry[:40]:<40} | {row['total_jobs']:4d} jobs | {row['unique_companies']:3d} companies")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Career interest prediction")
        print(f"   • Industry trend analysis")
        print(f"   • Skill demand forecasting")
        print(f"   • Educational program planning")
    
    # INSIGHT 3: COMPANY SIZE VS FOLLOWING CORRELATION
    print(f"\n📈 INSIGHT 3: COMPANY SIZE VS FOLLOWING BEHAVIOR")
    print("-"*60)
    print(f"💡 Concept: Do users prefer large or small companies?")
    
    if 'company/employeeCount' in df.columns:
        # Company size analysis
        df['company_size_category'] = pd.cut(df['company/employeeCount'], 
                                           bins=[0, 50, 250, 1000, 5000, float('inf')],
                                           labels=['Startup', 'Small', 'Medium', 'Large', 'Enterprise'])
        
        size_analysis = df.groupby('company_size_category').agg({
            company_id_col: 'count',
            'company/name': 'nunique'
        })
        size_analysis.columns = ['total_jobs', 'unique_companies']
        size_analysis['avg_jobs_per_company'] = (size_analysis['total_jobs'] / size_analysis['unique_companies']).round(1)
        
        print(f"\n📊 COMPANY SIZE PREFERENCE ANALYSIS:")
        for size, row in size_analysis.iterrows():
            if pd.notna(size):
                pct_jobs = (row['total_jobs'] / following_count) * 100
                print(f"   • {size:<10}: {int(row['total_jobs']):4d} jobs (%{pct_jobs:.1f}) | {int(row['unique_companies']):3d} companies | {row['avg_jobs_per_company']:.1f} avg jobs/company")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Startup vs enterprise preference")
        print(f"   • Job market segmentation")
        print(f"   • Company growth strategy insights")
    
    # INSIGHT 4: GEOGRAPHIC FOLLOWING PATTERNS
    print(f"\n🌍 INSIGHT 4: GEOGRAPHIC FOLLOWING PATTERNS")
    print("-"*60)
    print(f"💡 Concept: Location-based company following preferences")
    
    if 'formattedLocation' in df.columns:
        # Geographic analysis
        location_analysis = df.groupby('formattedLocation').agg({
            company_id_col: 'count',
            'company/name': 'nunique'
        })
        location_analysis.columns = ['total_jobs', 'unique_companies']
        location_analysis = location_analysis.sort_values('total_jobs', ascending=False)
        
        print(f"\n📊 TOP LOCATIONS BY FOLLOWING ACTIVITY:")
        for i, (location, row) in enumerate(location_analysis.head(10).iterrows(), 1):
            pct = (row['total_jobs'] / following_count) * 100
            print(f"   {i:2d}. {location[:35]:<35} | {row['total_jobs']:4d} jobs (%{pct:.1f}) | {row['unique_companies']:3d} companies")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Regional job market analysis")
        print(f"   • Location-based targeting")
        print(f"   • Remote vs office preference")
        print(f"   • Economic activity mapping")
    
    # INSIGHT 5: POSTING FREQUENCY VS POPULARITY
    print(f"\n📊 INSIGHT 5: JOB POSTING FREQUENCY VS COMPANY POPULARITY")
    print("-"*60)
    print(f"💡 Concept: Do popular companies post more jobs?")
    
    if company_id_col in df.columns:
        # Posting frequency analysis
        posting_stats = df.groupby(company_id_col).agg({
            'company/name': 'first',
            following_col: 'count'
        }).reset_index()
        posting_stats.columns = ['company_id', 'company_name', 'job_count']
        posting_stats = posting_stats.sort_values('job_count', ascending=False)
        
        # Categorize by posting frequency
        posting_stats['posting_category'] = pd.cut(posting_stats['job_count'],
                                                 bins=[0, 1, 5, 20, 50, float('inf')],
                                                 labels=['Occasional', 'Regular', 'Active', 'Very Active', 'Hyper Active'])
        
        category_analysis = posting_stats['posting_category'].value_counts()
        
        print(f"\n📊 COMPANY POSTING BEHAVIOR DISTRIBUTION:")
        for category, count in category_analysis.items():
            pct = (count / len(posting_stats)) * 100
            print(f"   • {category:<12}: {count:3d} companies (%{pct:.1f})")
        
        print(f"\n🏆 HYPER ACTIVE RECRUITERS (50+ job postings):")
        hyper_active = posting_stats[posting_stats['posting_category'] == 'Hyper Active'].head(10)
        for i, (_, row) in enumerate(hyper_active.iterrows(), 1):
            print(f"   {i:2d}. {row['company_name'][:40]:<40} | {row['job_count']:3d} jobs")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Recruiter activity monitoring")
        print(f"   • Market saturation analysis")
        print(f"   • Competition intensity measurement")
        print(f"   • Hiring trend prediction")
    
    # INSIGHT 6: SALARY CORRELATION WITH FOLLOWING
    print(f"\n💰 INSIGHT 6: SALARY LEVELS VS COMPANY FOLLOWING")
    print("-"*60)
    print(f"💡 Concept: Do users follow higher-paying companies more?")
    
    salary_cols = [col for col in df.columns if 'salary' in col.lower() or 'compensation' in col.lower()]
    if salary_cols:
        salary_col = salary_cols[0]
        print(f"   Using salary column: {salary_col}")
        
        # Salary analysis (if numeric)
        if df[salary_col].dtype in ['int64', 'float64']:
            salary_analysis = df.groupby(company_id_col).agg({
                'company/name': 'first',
                salary_col: 'mean',
                following_col: 'count'
            }).reset_index()
            salary_analysis.columns = ['company_id', 'company_name', 'avg_salary', 'job_count']
            salary_analysis = salary_analysis.dropna().sort_values('avg_salary', ascending=False)
            
            print(f"\n📊 TOP COMPANIES BY AVERAGE SALARY:")
            for i, (_, row) in enumerate(salary_analysis.head(10).iterrows(), 1):
                print(f"   {i:2d}. {row['company_name'][:35]:<35} | ${row['avg_salary']:8,.0f} avg | {row['job_count']:3d} jobs")
        
        print(f"\n🎯 Business Applications:")
        print(f"   • Salary benchmarking")
        print(f"   • Compensation competitiveness")
        print(f"   • Career progression insights")
    
    # INSIGHT 7: RECOMMENDATION ENGINE POTENTIAL
    print(f"\n🤖 INSIGHT 7: RECOMMENDATION ENGINE OPPORTUNITIES")
    print("-"*60)
    print(f"💡 Concept: Build personalized job recommendations")
    
    print(f"\n🎯 RECOMMENDATION ALGORITHMS POSSIBLE:")
    print(f"   • 'Users who follow X also follow Y'")
    print(f"   • Industry-based recommendations")
    print(f"   • Company size preference matching")
    print(f"   • Location-based job suggestions")
    print(f"   • Salary range matching")
    print(f"   • Career progression path prediction")
    
    print(f"\n🔧 TECHNICAL IMPLEMENTATION:")
    print(f"   • Collaborative filtering")
    print(f"   • Content-based filtering")
    print(f"   • Matrix factorization")
    print(f"   • Machine learning clustering")
    
    # INSIGHT 8: MARKET INTELLIGENCE
    print(f"\n📈 INSIGHT 8: MARKET INTELLIGENCE & COMPETITIVE ANALYSIS")
    print("-"*60)
    print(f"💡 Concept: Strategic business intelligence")
    
    print(f"\n🎯 STRATEGIC INSIGHTS AVAILABLE:")
    print(f"   • Market share by company")
    print(f"   • Industry growth trends")
    print(f"   • Competitive positioning")
    print(f"   • Talent acquisition strategies")
    print(f"   • Brand perception analysis")
    print(f"   • Hiring demand forecasting")
    
    print(f"\n💼 BUSINESS STAKEHOLDER VALUE:")
    print(f"   • HR Directors: Recruitment strategy")
    print(f"   • Marketing Teams: Employer branding")
    print(f"   • Business Analysts: Market research")
    print(f"   • Job Seekers: Career guidance")
    print(f"   • Investors: Market opportunity assessment")
    
    # SUMMARY
    print(f"\n" + "="*70)
    print(f"🎯 SUMMARY: FOLLOWINGSTATE VALUE PROPOSITION")
    print("="*70)
    
    print(f"✅ HIGH VALUE INSIGHTS:")
    print(f"   1. 🏆 Company Popularity Ranking")
    print(f"   2. 👤 User Interest Profiling") 
    print(f"   3. 📊 Market Share Analysis")
    print(f"   4. 🌍 Geographic Preferences")
    print(f"   5. 💰 Salary-Following Correlation")
    print(f"   6. 🤖 Recommendation Engine")
    print(f"   7. 📈 Competitive Intelligence")
    print(f"   8. 🎯 Strategic Business Intelligence")
    
    print(f"\n💡 RECOMMENDATION:")
    print(f"   🔧 Keep and enhance this column!")
    print(f"   📊 Extract boolean: isFollowedCompany")
    print(f"   🚀 Build analytics dashboard")
    print(f"   🎯 Create business intelligence reports")
    
    return df

if __name__ == "__main__":
    result = analyze_followingState_insights() 