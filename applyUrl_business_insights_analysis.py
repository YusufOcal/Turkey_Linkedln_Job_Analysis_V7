import pandas as pd
import numpy as np
import re
from urllib.parse import urlparse, parse_qs
from collections import Counter

def analyze_applyUrl_business_insights():
    """applyUrl sütunundan business insights çıkarma analizi"""
    
    print("💼 APPLYURL BUSINESS INSIGHTS ANALYSIS")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    col_name = 'applyUrl'
    print(f"🔍 Analiz edilen sütun: {col_name}")
    print("="*70)
    
    # INSIGHT 1: ATS PLATFORM MARKET ANALYSIS
    print(f"\n📊 INSIGHT 1: ATS PLATFORM MARKET ANALİZİ")
    print("-"*50)
    
    ats_platforms = {
        'Greenhouse': ['greenhouse.io', 'grnh.se'],
        'Lever': ['lever.co'],
        'Ashby': ['ashbyhq.com'],
        'Workable': ['workable.com'],
        'SmartRecruiters': ['smartrecruiters.com'],
        'BambooHR': ['bamboohr.com'],
        'iCIMS': ['icims.com'],
        'Taleo': ['taleo.'],
        'SuccessFactors': ['successfactors.com'],
        'ADP': ['adp.com'],
        'Talentics': ['talentics.app'],
        'Recruitics': ['recruitics.com'],
        'Peoplise': ['peoplise.com'],
        'PeopleBox': ['peoplebox.biz'],
        'Typeform': ['typeform.com'],
        'Braintrust': ['usebraintrust.com'],
        'Micro1': ['micro1.ai'],
        'DataAnnotation': ['dataannotation.tech']
    }
    
    platform_usage = {}
    platform_examples = {}
    
    for url in df[col_name].dropna():
        url_str = str(url).lower()
        for platform, domains in ats_platforms.items():
            if any(domain in url_str for domain in domains):
                platform_usage[platform] = platform_usage.get(platform, 0) + 1
                if platform not in platform_examples:
                    platform_examples[platform] = url_str[:60]
                break
    
    # LinkedIn direct applications
    linkedin_count = sum(1 for url in df[col_name].dropna() if 'linkedin.com/job-apply' in str(url).lower())
    platform_usage['LinkedIn Direct'] = linkedin_count
    
    total_urls = df[col_name].notna().sum()
    print(f"🏆 ATS PLATFORM MARKET SHARE:")
    sorted_platforms = sorted(platform_usage.items(), key=lambda x: x[1], reverse=True)
    
    for platform, count in sorted_platforms:
        percentage = (count / total_urls) * 100
        print(f"   • {platform}: {count:,} (%{percentage:.1f})")
        if platform in platform_examples:
            print(f"     Example: {platform_examples[platform]}...")
        print()
    
    # INSIGHT 2: COMPANY RECRUITMENT STRATEGY ANALYSIS
    print(f"\n🎯 INSIGHT 2: COMPANY RECRUITMENT STRATEGY ANALİZİ")
    print("-"*50)
    
    recruitment_strategies = {
        'Direct Career Page': 0,
        'External ATS': 0,
        'LinkedIn Native': 0,
        'Third-party Forms': 0,
        'Redirect Services': 0
    }
    
    strategy_examples = {key: [] for key in recruitment_strategies.keys()}
    
    for url in df[col_name].dropna():
        url_str = str(url).lower()
        
        if 'linkedin.com/job-apply' in url_str:
            recruitment_strategies['LinkedIn Native'] += 1
            if len(strategy_examples['LinkedIn Native']) < 2:
                strategy_examples['LinkedIn Native'].append(url_str[:50])
        elif any(platform in url_str for platform_list in ats_platforms.values() for platform in platform_list):
            recruitment_strategies['External ATS'] += 1
            if len(strategy_examples['External ATS']) < 2:
                strategy_examples['External ATS'].append(url_str[:50])
        elif 'redirect' in url_str or 'recruitics' in url_str:
            recruitment_strategies['Redirect Services'] += 1
            if len(strategy_examples['Redirect Services']) < 2:
                strategy_examples['Redirect Services'].append(url_str[:50])
        elif any(indicator in url_str for indicator in ['/careers', '/jobs', '/apply']):
            recruitment_strategies['Direct Career Page'] += 1
            if len(strategy_examples['Direct Career Page']) < 2:
                strategy_examples['Direct Career Page'].append(url_str[:50])
        else:
            recruitment_strategies['Third-party Forms'] += 1
            if len(strategy_examples['Third-party Forms']) < 2:
                strategy_examples['Third-party Forms'].append(url_str[:50])
    
    print(f"📈 RECRUITMENT STRATEGY DISTRIBUTION:")
    for strategy, count in sorted(recruitment_strategies.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_urls) * 100
        print(f"   • {strategy}: {count:,} (%{percentage:.1f})")
        if strategy_examples[strategy]:
            print(f"     Examples: {', '.join(strategy_examples[strategy])}")
        print()
    
    # INSIGHT 3: COMPANY SIZE vs ATS PREFERENCE
    print(f"\n🏢 INSIGHT 3: COMPANY SIZE vs ATS PREFERENCE")
    print("-"*50)
    
    if 'company/employeeCount' in df.columns:
        # Company size categories
        def categorize_company_size(employee_count):
            if pd.isna(employee_count):
                return 'Unknown'
            elif employee_count < 50:
                return 'Startup (1-50)'
            elif employee_count < 250:
                return 'Small (51-250)'
            elif employee_count < 1000:
                return 'Medium (251-1K)'
            elif employee_count < 5000:
                return 'Large (1K-5K)'
            else:
                return 'Enterprise (5K+)'
        
        df['company_size_category'] = df['company/employeeCount'].apply(categorize_company_size)
        
        # ATS preference by company size
        size_ats_preference = {}
        
        for size in df['company_size_category'].unique():
            size_data = df[df['company_size_category'] == size]
            size_urls = size_data[col_name].dropna()
            
            size_strategies = {
                'LinkedIn Native': 0,
                'External ATS': 0,
                'Direct Career': 0,
                'Other': 0
            }
            
            for url in size_urls:
                url_str = str(url).lower()
                if 'linkedin.com/job-apply' in url_str:
                    size_strategies['LinkedIn Native'] += 1
                elif any(platform in url_str for platform_list in ats_platforms.values() for platform in platform_list):
                    size_strategies['External ATS'] += 1
                elif any(indicator in url_str for indicator in ['/careers', '/jobs']):
                    size_strategies['Direct Career'] += 1
                else:
                    size_strategies['Other'] += 1
            
            size_ats_preference[size] = size_strategies
        
        print(f"📊 COMPANY SIZE vs RECRUITMENT PREFERENCE:")
        for size, strategies in size_ats_preference.items():
            total_size = sum(strategies.values())
            if total_size > 0:
                print(f"\n   🏢 {size} ({total_size} companies):")
                for strategy, count in sorted(strategies.items(), key=lambda x: x[1], reverse=True):
                    pct = (count / total_size) * 100 if total_size > 0 else 0
                    print(f"     • {strategy}: {count} (%{pct:.1f})")
    
    # INSIGHT 4: SECURITY & COMPLIANCE ANALYSIS
    print(f"\n🔒 INSIGHT 4: SECURITY & COMPLIANCE ANALİZİ")
    print("-"*50)
    
    security_metrics = {
        'HTTPS Compliant': 0,
        'HTTP Insecure': 0,
        'Certificate Issues': 0,
        'Suspicious Domains': 0
    }
    
    suspicious_patterns = ['bit.ly', 'tinyurl', 'shorturl', 'temp', 'test']
    
    for url in df[col_name].dropna():
        url_str = str(url).strip()
        
        if url_str.startswith('https://'):
            security_metrics['HTTPS Compliant'] += 1
        elif url_str.startswith('http://'):
            security_metrics['HTTP Insecure'] += 1
        
        if any(pattern in url_str.lower() for pattern in suspicious_patterns):
            security_metrics['Suspicious Domains'] += 1
    
    print(f"🛡️ SECURITY POSTURE:")
    for metric, count in security_metrics.items():
        percentage = (count / total_urls) * 100 if total_urls > 0 else 0
        status = "✅" if metric == 'HTTPS Compliant' else "⚠️" if count > 0 else "✅"
        print(f"   {status} {metric}: {count:,} (%{percentage:.1f})")
    
    # INSIGHT 5: APPLICATION COMPLEXITY ANALYSIS
    print(f"\n🔗 INSIGHT 5: APPLICATION COMPLEXITY ANALİZİ")
    print("-"*50)
    
    complexity_metrics = {
        'Simple Direct Apply': 0,
        'Medium (2-3 steps)': 0,
        'Complex (Multi-step)': 0,
        'External Redirect': 0
    }
    
    for url in df[col_name].dropna():
        url_str = str(url).lower()
        
        # Analyze URL complexity
        if 'linkedin.com/job-apply' in url_str:
            complexity_metrics['Simple Direct Apply'] += 1
        elif 'redirect' in url_str or len(url_str) > 200:
            complexity_metrics['External Redirect'] += 1
        elif any(indicator in url_str for indicator in ['form', 'application', 'apply']):
            complexity_metrics['Medium (2-3 steps)'] += 1
        else:
            complexity_metrics['Complex (Multi-step)'] += 1
    
    print(f"⚡ APPLICATION COMPLEXITY DISTRIBUTION:")
    for complexity, count in sorted(complexity_metrics.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_urls) * 100
        print(f"   • {complexity}: {count:,} (%{percentage:.1f})")
    
    # INSIGHT 6: GEOGRAPHIC & LANGUAGE PREFERENCES
    print(f"\n🌍 INSIGHT 6: GEOGRAPHIC & TECHNOLOGY PREFERENCES")
    print("-"*50)
    
    domain_origins = {
        '.com': 'Global/US',
        '.io': 'Tech/Startup',
        '.co': 'Modern/International', 
        '.ai': 'AI/Tech',
        '.app': 'Mobile/Modern',
        '.tech': 'Technology',
        '.biz': 'Business',
        'tr': 'Turkey'
    }
    
    origin_counts = {}
    
    for url in df[col_name].dropna():
        for tld, origin in domain_origins.items():
            if tld in str(url).lower():
                origin_counts[origin] = origin_counts.get(origin, 0) + 1
                break
    
    print(f"🌐 DOMAIN ORIGIN PREFERENCES:")
    for origin, count in sorted(origin_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_urls) * 100
        print(f"   • {origin}: {count:,} (%{percentage:.1f})")
    
    # BUSINESS RECOMMENDATIONS
    print(f"\n💡 BUSINESS INSIGHTS & ÖNERİLER")
    print("="*70)
    
    insights = []
    
    # Market analysis insights
    if platform_usage:
        top_ats = sorted_platforms[0]
        insights.append(f"🏆 MARKET LEADER: {top_ats[0]} dominates with {top_ats[1]:,} implementations")
    
    # Security insights
    https_rate = (security_metrics['HTTPS Compliant'] / total_urls) * 100 if total_urls > 0 else 0
    if https_rate > 95:
        insights.append(f"✅ SECURITY EXCELLENCE: {https_rate:.1f}% HTTPS adoption shows strong security posture")
    elif https_rate < 90:
        insights.append(f"⚠️ SECURITY CONCERN: Only {https_rate:.1f}% HTTPS adoption needs improvement")
    
    # Strategy insights
    linkedin_pct = (recruitment_strategies['LinkedIn Native'] / total_urls) * 100 if total_urls > 0 else 0
    if linkedin_pct > 40:
        insights.append(f"📱 LINKEDIN DOMINANCE: {linkedin_pct:.1f}% companies rely on LinkedIn native applications")
    
    # Complexity insights
    simple_pct = (complexity_metrics['Simple Direct Apply'] / total_urls) * 100 if total_urls > 0 else 0
    if simple_pct > 30:
        insights.append(f"⚡ UX FOCUS: {simple_pct:.1f}% prioritize simple application process")
    
    print(f"KEY INSIGHTS:")
    for i, insight in enumerate(insights, 1):
        print(f"   {i}. {insight}")
    
    # Strategic recommendations
    print(f"\n🎯 STRATEJİK ÖNERİLER:")
    print(f"1. ATS INTEGRATION: Top platforms için API integration opportunities")
    print(f"2. SECURITY COMPLIANCE: HTTPS enforcement for better candidate trust")
    print(f"3. USER EXPERIENCE: Simple application process increases conversion")
    print(f"4. MARKET POSITIONING: LinkedIn native vs external ATS strategy")
    print(f"5. COMPETITIVE INTELLIGENCE: ATS choice indicates company tech maturity")
    
    # ROI potential
    print(f"\n💰 POTENTIAL BUSINESS VALUE:")
    print(f"   📊 Market Intelligence: ATS vendor relationships & partnerships")
    print(f"   🎯 Sales Targeting: Tech stack analysis for B2B opportunities") 
    print(f"   📈 Benchmarking: Company recruitment maturity assessment")
    print(f"   🔍 Competitive Analysis: Recruitment strategy comparison")
    
    return df

if __name__ == "__main__":
    result = analyze_applyUrl_business_insights() 