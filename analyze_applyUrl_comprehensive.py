import pandas as pd
import numpy as np
import re
from urllib.parse import urlparse
from collections import Counter

def analyze_applyUrl_comprehensive():
    """applyUrl sütunu için 8-Phase kapsamlı analiz"""
    
    print("🔗 APPLYURL SÜTUNU KAPSAMLI ANALİZ")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır, {df.shape[1]:,} sütun")
    
    col_name = 'applyUrl'
    if col_name not in df.columns:
        print(f"❌ HATA: {col_name} sütunu bulunamadı!")
        return
    
    print(f"\n🔍 ANALİZ EDİLEN SÜTUN: {col_name}")
    print("="*70)
    
    # PHASE 1: SÜTUNUN TEMSİL ETTİĞİ ANLAM
    print(f"\n📖 PHASE 1: SÜTUNUN ANLAMI VE TEMSİLİ")
    print("-"*50)
    
    print(f"SÜTUN TANIMI:")
    print(f"• applyUrl: İş başvurusu için kullanılacak URL adresi")
    print(f"• Candidate'ların job application submit edeceği web sayfası")
    print(f"• External job boards, company career pages, ATS systems")
    print(f"• Application conversion tracking için kritik endpoint")
    print(f"• User experience ve application success rate'i etkileyen faktör")
    
    # PHASE 2: DATA CONSISTENCY & INTEGRITY CHECK
    print(f"\n🔍 PHASE 2: VERİ TUTARLILIĞI VE BÜTÜNLÜK KONTROLÜ")
    print("-"*50)
    
    # Temel istatistikler
    total_rows = len(df)
    null_count = df[col_name].isnull().sum()
    filled_count = total_rows - null_count
    null_pct = (null_count / total_rows) * 100
    unique_count = df[col_name].nunique()
    
    print(f"📊 TEMEL İSTATİSTİKLER:")
    print(f"   • Toplam kayıt: {total_rows:,}")
    print(f"   • Dolu kayıt: {filled_count:,} ({100-null_pct:.1f}%)")
    print(f"   • Boş kayıt: {null_count:,} ({null_pct:.1f}%)")
    print(f"   • Benzersiz değer: {unique_count:,}")
    print(f"   • Data type: {df[col_name].dtype}")
    
    # URL format analysis
    print(f"\n🔗 URL FORMAT ANALİZİ:")
    
    # Valid URLs check
    valid_urls = 0
    invalid_urls = []
    url_lengths = []
    domains = []
    protocols = []
    
    for idx, url in df[col_name].dropna().items():
        url_str = str(url).strip()
        url_lengths.append(len(url_str))
        
        # Basic URL validation
        if url_str.startswith(('http://', 'https://')):
            try:
                parsed = urlparse(url_str)
                if parsed.netloc:
                    valid_urls += 1
                    domains.append(parsed.netloc.lower())
                    protocols.append(parsed.scheme.lower())
                else:
                    invalid_urls.append(url_str[:100])
            except:
                invalid_urls.append(url_str[:100])
        else:
            invalid_urls.append(url_str[:100])
    
    print(f"   • Valid URLs: {valid_urls:,} (%{valid_urls/filled_count*100:.1f})")
    print(f"   • Invalid URLs: {len(invalid_urls):,}")
    print(f"   • Avg URL length: {np.mean(url_lengths):.1f} characters")
    print(f"   • Max URL length: {max(url_lengths)} characters")
    print(f"   • Min URL length: {min(url_lengths)} characters")
    
    if invalid_urls:
        print(f"\n⚠️  INVALID URL ÖRNEKLERI:")
        for i, invalid_url in enumerate(invalid_urls[:5], 1):
            print(f"   {i}. {invalid_url}...")
    
    # Protocol analysis
    print(f"\n🔒 PROTOCOL ANALİZİ:")
    protocol_counts = Counter(protocols)
    for protocol, count in protocol_counts.most_common():
        pct = (count / len(protocols)) * 100 if len(protocols) > 0 else 0
        print(f"   • {protocol}: {count:,} (%{pct:.1f})")
    
    # Domain analysis
    print(f"\n🌐 DOMAIN ANALİZİ:")
    domain_counts = Counter(domains)
    print(f"   • Unique domains: {len(domain_counts)}")
    print(f"   • Top domains:")
    for domain, count in domain_counts.most_common(10):
        pct = (count / len(domains)) * 100 if len(domains) > 0 else 0
        print(f"     - {domain}: {count:,} (%{pct:.1f})")
    
    # PHASE 3: DATA TYPE COMPATIBILITY
    print(f"\n🔧 PHASE 3: VERİ TİPİ UYUMLULUK KONTROLÜ")
    print("-"*50)
    
    current_dtype = df[col_name].dtype
    print(f"Mevcut veri tipi: {current_dtype}")
    
    # Sample values için type check
    sample_values = df[col_name].dropna().head(10)
    print(f"\nÖrnek değerler:")
    for i, value in enumerate(sample_values, 1):
        value_type = type(value).__name__
        value_str = str(value)
        print(f"   {i:2d}. {value_str[:80]}... (type: {value_type})")
    
    # Type compatibility check
    print(f"\n🔍 TİP UYUMLULUK DEĞERLENDİRMESİ:")
    if current_dtype == 'object':
        print(f"✅ String/Object type uygun - URL strings için ideal")
    else:
        print(f"⚠️  Object olmayan tip: {current_dtype}")
        print(f"   → String'e convert etmek gerekebilir")
    
    # PHASE 4: NULL DENSITY ANALYSIS
    print(f"\n🕳️ PHASE 4: BOŞ ALAN YOĞUNLUĞU ANALİZİ")
    print("-"*50)
    
    print(f"Null yoğunluğu: %{null_pct:.1f}")
    
    if null_pct > 0:
        print(f"\n💡 NULL DEĞERLERİ DOLDURMA STRATEJİLERİ:")
        
        # Strategy 1: Company website'den türet
        print(f"1. STRATEGY: Company website'den construction")
        if 'companyLinkedinUrl' in df.columns:
            null_with_company = df[df[col_name].isnull() & df['companyLinkedinUrl'].notna()]
            print(f"   • {len(null_with_company):,} null URL'de company LinkedIn var")
            print(f"   • LinkedIn profile'dan career page construction yapılabilir")
        
        # Strategy 2: Default career pages
        print(f"\n2. STRATEGY: Generic application endpoints")
        print(f"   • company/universalName + '/careers' pattern")
        print(f"   • LinkedIn Jobs default application flow")
        
        # Strategy 3: Similar job applications
        print(f"\n3. STRATEGY: Similar job pattern matching")
        print(f"   • Aynı company'nin diğer job'larından pattern çıkarma")
        print(f"   • Domain consistency check ile auto-generation")
        
    else:
        print(f"✅ NULL YOK: Tüm değerler dolu")
    
    # PHASE 5: DATA TYPE OPTIMIZATION
    print(f"\n⚡ PHASE 5: VERİ TİPİ OPTİMİZASYONU")
    print("-"*50)
    
    memory_current = df[col_name].memory_usage(deep=True) / 1024**2
    print(f"Mevcut memory kullanımı: {memory_current:.2f} MB")
    
    # URL-specific optimizations
    print(f"\n🔗 URL-SPECIFIC OPTİMİZASYONLAR:")
    
    # String optimization
    print(f"   • String optimization potential:")
    print(f"     - URL normalization (case, trailing slashes)")
    print(f"     - Parameter ordering standardization") 
    print(f"     - Compression through domain mapping")
    
    # Domain categorization
    domain_categories = {
        'external_ats': 0,
        'company_direct': 0,
        'job_boards': 0,
        'recruitment_platforms': 0,
        'other': 0
    }
    
    for domain in domains:
        if any(keyword in domain for keyword in ['talentics', 'workable', 'greenhouse', 'lever']):
            domain_categories['external_ats'] += 1
        elif any(keyword in domain for keyword in ['indeed', 'glassdoor', 'monster']):
            domain_categories['job_boards'] += 1
        elif any(keyword in domain for keyword in ['recruitics', 'smartrecruiters']):
            domain_categories['recruitment_platforms'] += 1
        elif 'linkedin' not in domain:
            domain_categories['company_direct'] += 1
        else:
            domain_categories['other'] += 1
    
    print(f"\n📊 DOMAIN KATEGORİZASYONU:")
    for category, count in domain_categories.items():
        pct = (count / len(domains)) * 100 if len(domains) > 0 else 0
        print(f"   • {category}: {count:,} (%{pct:.1f})")
    
    # PHASE 6: FORMAT STANDARDIZATION
    print(f"\n🔤 PHASE 6: FORMAT STANDARDIZASYONU")
    print("-"*50)
    
    # URL format issues
    format_issues = {
        'mixed_case_domains': [],
        'trailing_slashes': [],
        'parameter_inconsistency': [],
        'protocol_inconsistency': [],
        'encoding_issues': []
    }
    
    for url in df[col_name].dropna().head(1000):  # Sample first 1000
        url_str = str(url).strip()
        
        try:
            parsed = urlparse(url_str)
            
            # Mixed case domains
            if parsed.netloc != parsed.netloc.lower():
                format_issues['mixed_case_domains'].append(url_str[:50])
            
            # Trailing slashes
            if url_str.endswith('/') and '?' not in url_str:
                format_issues['trailing_slashes'].append(url_str[:50])
            
            # Protocol inconsistency (HTTP vs HTTPS)
            if parsed.scheme == 'http':
                format_issues['protocol_inconsistency'].append(url_str[:50])
            
            # Encoding issues
            if '%' in url_str and '%20' in url_str:
                format_issues['encoding_issues'].append(url_str[:50])
                
        except:
            continue
    
    print(f"FORMAT KONTROLLERI:")
    for issue_type, issues in format_issues.items():
        print(f"   • {issue_type}: {len(issues)} örnekler")
        if issues:
            print(f"     Örnek: {issues[0]}...")
    
    # PHASE 7: MULTIPLE PATTERN ANALYSIS
    print(f"\n🔍 PHASE 7: ÇOK DEĞİŞKENLİ PATTERN ANALİZİ")
    print("-"*50)
    
    # URL pattern analysis
    patterns = {
        'direct_company_careers': 0,
        'external_ats_redirect': 0,
        'job_board_redirect': 0,
        'linkedin_apply': 0,
        'custom_application_form': 0
    }
    
    pattern_examples = {key: [] for key in patterns.keys()}
    
    for url in df[col_name].dropna():
        url_str = str(url).lower()
        
        if '/careers' in url_str or '/jobs' in url_str:
            patterns['direct_company_careers'] += 1
            if len(pattern_examples['direct_company_careers']) < 3:
                pattern_examples['direct_company_careers'].append(url_str[:60])
        elif 'redirect' in url_str or 'recruitics' in url_str:
            patterns['external_ats_redirect'] += 1
            if len(pattern_examples['external_ats_redirect']) < 3:
                pattern_examples['external_ats_redirect'].append(url_str[:60])
        elif 'linkedin' in url_str:
            patterns['linkedin_apply'] += 1
            if len(pattern_examples['linkedin_apply']) < 3:
                pattern_examples['linkedin_apply'].append(url_str[:60])
        elif any(board in url_str for board in ['indeed', 'glassdoor', 'monster']):
            patterns['job_board_redirect'] += 1
            if len(pattern_examples['job_board_redirect']) < 3:
                pattern_examples['job_board_redirect'].append(url_str[:60])
        else:
            patterns['custom_application_form'] += 1
            if len(pattern_examples['custom_application_form']) < 3:
                pattern_examples['custom_application_form'].append(url_str[:60])
    
    print(f"URL PATTERN DAĞILIMI:")
    for pattern, count in patterns.items():
        pct = (count / filled_count) * 100 if filled_count > 0 else 0
        print(f"   • {pattern}: {count:,} (%{pct:.1f})")
        if pattern_examples[pattern]:
            print(f"     Örnekler: {', '.join(pattern_examples[pattern])}")
        print()
    
    # PHASE 8: COLUMN SIMILARITY ANALYSIS
    print(f"\n🔗 PHASE 8: SÜTUN BENZERLİK ANALİZİ")
    print("-"*50)
    
    # Related columns to compare
    similar_candidates = [
        'link',
        'companyLinkedinUrl',
        'recruiter/profileUrl',
        'company/logo'
    ]
    
    similarities = []
    
    for candidate in similar_candidates:
        if candidate in df.columns:
            print(f"\n{col_name} vs {candidate}:")
            
            # Sample comparison
            sample_comparison = []
            for i in range(min(5, len(df))):
                url1 = str(df[col_name].iloc[i]) if pd.notna(df[col_name].iloc[i]) else 'NULL'
                url2 = str(df[candidate].iloc[i]) if pd.notna(df[candidate].iloc[i]) else 'NULL'
                sample_comparison.append((url1[:50], url2[:50]))
            
            print(f"   Sample comparisons:")
            for i, (url1, url2) in enumerate(sample_comparison, 1):
                print(f"   {i}. applyUrl: {url1}...")
                print(f"      {candidate}: {url2}...")
                print()
            
            # Domain overlap analysis
            if candidate in ['link', 'companyLinkedinUrl']:
                apply_domains = set()
                candidate_domains = set()
                
                for url in df[col_name].dropna():
                    try:
                        domain = urlparse(str(url)).netloc.lower()
                        apply_domains.add(domain)
                    except:
                        pass
                
                for url in df[candidate].dropna():
                    try:
                        domain = urlparse(str(url)).netloc.lower()
                        candidate_domains.add(domain)
                    except:
                        pass
                
                if apply_domains and candidate_domains:
                    overlap = len(apply_domains.intersection(candidate_domains))
                    similarity = overlap / len(apply_domains.union(candidate_domains))
                    
                    print(f"   Domain overlap analysis:")
                    print(f"   • {col_name} unique domains: {len(apply_domains)}")
                    print(f"   • {candidate} unique domains: {len(candidate_domains)}")
                    print(f"   • Domain overlap: {overlap}")
                    print(f"   • Similarity: {similarity:.1%}")
                    
                    if similarity > 0.7:
                        similarities.append((candidate, similarity, "HIGH - Consider consolidation"))
                    elif similarity > 0.3:
                        similarities.append((candidate, similarity, "MEDIUM - Review relationship"))
                    else:
                        similarities.append((candidate, similarity, "LOW - Different purposes"))
    
    # Final recommendations
    print(f"\n💡 SONUÇ VE ÖNERİLER")
    print("="*50)
    
    recommendations = []
    
    # Data quality recommendations
    if null_pct > 10:
        recommendations.append(f"🔧 NULL FIX: %{null_pct:.1f} null değeri company data'dan construction gerekiyor")
    
    if len(invalid_urls) > 0:
        recommendations.append(f"🔗 URL FIX: {len(invalid_urls)} invalid URL düzeltilmeli")
    
    if len(format_issues['protocol_inconsistency']) > 0:
        recommendations.append(f"🔒 SECURITY: HTTP URLs'i HTTPS'e convert edilmeli")
    
    # Performance recommendations
    if memory_current > 1:
        recommendations.append(f"💾 OPTİMİZASYON: URL normalization ile memory tasarrufu")
    
    # Business recommendations
    external_ats_pct = (patterns['external_ats_redirect'] / filled_count * 100) if filled_count > 0 else 0
    if external_ats_pct > 50:
        recommendations.append(f"📊 BUSINESS INSIGHT: %{external_ats_pct:.1f} external ATS - integration opportunity")
    
    if recommendations:
        print(f"ÖNERİLER:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
    else:
        print(f"✅ SÜTUN İYI DURUMDA: Major issue tespit edilmedi")
    
    # Strategic recommendations
    print(f"\n🎯 STRATEJİK ÖNERİLER:")
    print(f"1. URL VALIDATION: Broken link detection ve auto-correction")
    print(f"2. SECURITY ENHANCEMENT: HTTPS enforcement ve malicious URL screening")
    print(f"3. USER EXPERIENCE: Application success rate tracking by domain")
    print(f"4. BUSINESS INTELLIGENCE: ATS platform analysis ve integration opportunities")
    
    # Critical findings
    print(f"\n🚨 CRİTİK BULGULAR:")
    if null_pct > 15:
        print(f"   ⚠️  Yüksek null rate (%{null_pct:.1f}) - application accessibility sorunu")
    if len(invalid_urls) > filled_count * 0.05:
        print(f"   ⚠️  Yüksek invalid URL oranı - data quality problemi")
    if protocol_counts.get('http', 0) > 0:
        print(f"   🔒 Security risk: {protocol_counts.get('http', 0)} HTTP URL güvenlik riski")
    
    return df

if __name__ == "__main__":
    result = analyze_applyUrl_comprehensive() 