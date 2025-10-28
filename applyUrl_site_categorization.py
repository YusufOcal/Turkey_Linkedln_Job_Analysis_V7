import pandas as pd
from urllib.parse import urlparse
from collections import Counter
import re

def categorize_apply_urls():
    """applyUrl sütununu site bazında kategorilendirme"""
    
    print("🔗 APPLYURL SITE KATEGORİLENDİRME ANALİZİ")
    print("="*70)
    
    # Dataset yükle
    df = pd.read_csv('linkedin_jobs_dataset_workplace_optimized.csv')
    print(f"✅ Dataset yüklendi: {df.shape[0]:,} satır")
    
    col_name = 'applyUrl'
    valid_urls = df[col_name].dropna()
    print(f"🔍 Analiz edilen URL sayısı: {len(valid_urls):,}")
    print("="*70)
    
    # Kategorilendirme kuralları
    def categorize_url(url):
        url_str = str(url).lower()
        domain = urlparse(url_str).netloc.lower()
        
        # 1. LinkedIn Native
        if 'linkedin.com' in domain and '/job-apply' in url_str:
            return 'LinkedIn Native'
        
        # 2. ATS Platforms (Büyük recruitment sistemleri)
        ats_platforms = {
            'greenhouse.io': 'Greenhouse ATS',
            'grnh.se': 'Greenhouse ATS',
            'ashbyhq.com': 'Ashby ATS', 
            'lever.co': 'Lever ATS',
            'workable.com': 'Workable ATS',
            'icims.com': 'iCIMS ATS',
            'smartrecruiters.com': 'SmartRecruiters ATS',
            'bamboohr.com': 'BambooHR ATS',
            'taleo.net': 'Taleo ATS',
            'successfactors.com': 'SuccessFactors ATS'
        }
        
        for platform_domain, platform_name in ats_platforms.items():
            if platform_domain in domain:
                return platform_name
        
        # 3. Specialized Job Platforms
        specialized_platforms = {
            'micro1.ai': 'Micro1 Platform',
            'usebraintrust.com': 'Braintrust Platform',
            'dataannotation.tech': 'DataAnnotation Platform',
            'talentics.app': 'Talentics Platform',
            'peoplise.com': 'Peoplise Platform',
            'peoplebox.biz': 'PeopleBox Platform',
            'typeform.com': 'Typeform Platform'
        }
        
        for platform_domain, platform_name in specialized_platforms.items():
            if platform_domain in domain:
                return platform_name
        
        # 4. Redirect/Tracking Services
        redirect_services = ['recruitics.com', 'redirect', 'tracking', 'r.']
        if any(service in url_str for service in redirect_services):
            return 'Redirect/Tracking Service'
        
        # 5. Company Career Pages (Direct)
        career_indicators = ['/careers', '/jobs', '/apply', '/career', '/work-with-us']
        if any(indicator in url_str for indicator in career_indicators):
            return 'Company Career Page'
        
        # 6. Form Builders
        form_builders = ['tally.so', 'forms.gle', 'typeform.com', 'airtable.com']
        if any(builder in domain for builder in form_builders):
            return 'Form Builder'
        
        # 7. Third-party Job Boards
        job_boards = ['indeed.com', 'glassdoor.com', 'monster.com', 'ziprecruiter.com']
        if any(board in domain for board in job_boards):
            return 'Third-party Job Board'
        
        # 8. Other/Custom
        return 'Other/Custom Solution'
    
    # URL'leri kategorilere ayır
    print(f"\n📊 URL KATEGORİLENDİRME SONUÇLARI")
    print("-"*50)
    
    categories = {}
    category_examples = {}
    
    for url in valid_urls:
        category = categorize_url(url)
        
        if category not in categories:
            categories[category] = 0
            category_examples[category] = []
        
        categories[category] += 1
        
        # Her kategoriden 3 örnek sakla
        if len(category_examples[category]) < 3:
            category_examples[category].append(str(url)[:80])
    
    # Sonuçları sırala ve göster
    total_urls = len(valid_urls)
    sorted_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)
    
    print(f"🏆 KATEGORİ SIRALAMASI:")
    print()
    
    for i, (category, count) in enumerate(sorted_categories, 1):
        percentage = (count / total_urls) * 100
        print(f"   {i}. {category}")
        print(f"      📊 Count: {count:,} (%{percentage:.1f})")
        print(f"      📋 Examples:")
        
        for example in category_examples[category]:
            print(f"         • {example}")
        print()
    
    # Özet istatistikler
    print(f"📈 ÖZET İSTATİSTİKLER")
    print("-"*50)
    print(f"   📊 Toplam kategoriler: {len(categories)}")
    print(f"   🔗 Toplam URL'ler: {total_urls:,}")
    print(f"   🎯 En popüler kategori: {sorted_categories[0][0]} (%{(sorted_categories[0][1]/total_urls)*100:.1f})")
    
    # Top 3 kategoriler
    print(f"\n🏆 TOP 3 KATEGORİ:")
    for i in range(min(3, len(sorted_categories))):
        category, count = sorted_categories[i]
        pct = (count / total_urls) * 100
        print(f"   {i+1}. {category}: {count:,} (%{pct:.1f})")
    
    # Kategori dağılımını DataFrame olarak döndür
    category_df = pd.DataFrame([
        {'Category': cat, 'Count': count, 'Percentage': f"{(count/total_urls)*100:.1f}%"}
        for cat, count in sorted_categories
    ])
    
    print(f"\n💾 Kategori tablosunu 'applyUrl_categories.csv' olarak kaydediyorum...")
    category_df.to_csv('applyUrl_categories.csv', index=False)
    
    # Ana dataset'e kategori sütunu ekle
    df['applyUrl_category'] = df[col_name].apply(lambda x: categorize_url(x) if pd.notna(x) else 'No URL')
    
    print(f"💾 Güncellenmiş dataset'i 'linkedin_jobs_dataset_with_url_categories.csv' olarak kaydediyorum...")
    df.to_csv('linkedin_jobs_dataset_with_url_categories.csv', index=False)
    
    print(f"\n✅ ANALİZ TAMAMLANDI!")
    print(f"   📁 'applyUrl_categories.csv' - Kategori özet tablosu")
    print(f"   📁 'linkedin_jobs_dataset_with_url_categories.csv' - Ana dataset + kategoriler")
    
    return category_df, df

if __name__ == "__main__":
    categories, updated_df = categorize_apply_urls() 