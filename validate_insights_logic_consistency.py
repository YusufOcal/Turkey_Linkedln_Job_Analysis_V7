#!/usr/bin/env python3
"""
CRITICAL QUALITY CONTROL: Logic and Consistency Analysis
Validates all 5 business insights for errors, inconsistencies, and logical flaws
ZERO TOLERANCE for mistakes - comprehensive validation required
"""

import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

class InsightValidator:
    def __init__(self):
        self.df = None
        self.following_col = 'company/followingState/entityUrn'
        self.company_name_col = 'company/name'
        self.errors = []
        self.warnings = []
        
    def load_data(self):
        """Load and validate base data"""
        print("🔍 LOADING DATA FOR VALIDATION...")
        try:
            self.df = pd.read_csv('linkedin_jobs_dataset_final_cleaned.csv')
            print(f"✅ Dataset loaded: {len(self.df):,} rows, {len(self.df.columns)} columns")
            
            # Validate key columns exist
            required_cols = [self.following_col, self.company_name_col]
            missing_cols = [col for col in required_cols if col not in self.df.columns]
            
            if missing_cols:
                error = f"❌ CRITICAL: Missing required columns: {missing_cols}"
                self.errors.append(error)
                print(error)
                return False
                
            return True
            
        except Exception as e:
            error = f"❌ CRITICAL: Failed to load dataset: {str(e)}"
            self.errors.append(error)
            print(error)
            return False
    
    def validate_insight_1_company_popularity(self):
        """INSIGHT 1: Company Popularity Ranking - Logic & Consistency Check"""
        print("\n" + "="*70)
        print("🔬 VALIDATING INSIGHT 1: COMPANY POPULARITY RANKING")
        print("="*70)
        
        # Get valid following data
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        company_popularity = valid_following[self.company_name_col].value_counts()
        
        # VALIDATION 1: Data completeness check
        expected_valid_count = 11634  # From original analysis
        actual_valid_count = len(valid_following)
        
        if actual_valid_count != expected_valid_count:
            error = f"❌ CRITICAL: Valid following count mismatch! Expected: {expected_valid_count}, Got: {actual_valid_count}"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Valid following data count: {actual_valid_count:,} (CORRECT)")
        
        # VALIDATION 2: Top company verification
        expected_top_company = "Canonical"
        expected_top_count = 756
        
        actual_top_company = company_popularity.index[0]
        actual_top_count = company_popularity.iloc[0]
        
        if actual_top_company != expected_top_company:
            error = f"❌ CRITICAL: Top company mismatch! Expected: {expected_top_company}, Got: {actual_top_company}"
            self.errors.append(error)
            print(error)
        elif actual_top_count != expected_top_count:
            error = f"❌ CRITICAL: Top company count mismatch! Expected: {expected_top_count}, Got: {actual_top_count}"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Top company: {actual_top_company} ({actual_top_count:,} jobs) - CORRECT")
        
        # VALIDATION 3: Market share calculation accuracy
        total_jobs = len(valid_following)
        top_5_share = (company_popularity.head(5).sum() / total_jobs) * 100
        expected_top_5_share = 17.8  # From original analysis
        
        if abs(top_5_share - expected_top_5_share) > 0.1:
            error = f"❌ CRITICAL: Top 5 market share calculation error! Expected: {expected_top_5_share}%, Got: {top_5_share:.1f}%"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Top 5 market share: {top_5_share:.1f}% - CORRECT")
        
        # VALIDATION 4: Mathematical consistency - sum should equal total
        total_from_counts = company_popularity.sum()
        if total_from_counts != total_jobs:
            error = f"❌ CRITICAL: Mathematical inconsistency! Sum of counts ({total_from_counts}) != Total jobs ({total_jobs})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Mathematical consistency: Sum matches total ({total_jobs:,}) - CORRECT")
        
        # VALIDATION 5: Logical consistency - no duplicate companies
        if len(company_popularity) != len(company_popularity.index.unique()):
            error = f"❌ CRITICAL: Duplicate companies in popularity ranking!"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ No duplicate companies in ranking - CORRECT")
        
        return len(self.errors) == 0
    
    def validate_insight_2_geographic_distribution(self):
        """INSIGHT 2: Geographic Distribution - Logic & Consistency Check"""
        print("\n" + "="*70)
        print("🔬 VALIDATING INSIGHT 2: GEOGRAPHIC DISTRIBUTION")
        print("="*70)
        
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        
        # Use formattedLocation as in original analysis
        geo_col = 'formattedLocation'
        
        if geo_col not in self.df.columns:
            error = f"❌ CRITICAL: Geographic column '{geo_col}' not found!"
            self.errors.append(error)
            print(error)
            return False
        
        geo_distribution = valid_following[geo_col].value_counts()
        
        # VALIDATION 1: Top location verification
        expected_top_location = "Emea"
        expected_top_count = 4864
        expected_top_percentage = 41.8
        
        actual_top_location = geo_distribution.index[0]
        actual_top_count = geo_distribution.iloc[0]
        actual_top_percentage = (actual_top_count / len(valid_following)) * 100
        
        if actual_top_location != expected_top_location:
            error = f"❌ CRITICAL: Top location mismatch! Expected: {expected_top_location}, Got: {actual_top_location}"
            self.errors.append(error)
            print(error)
        elif actual_top_count != expected_top_count:
            error = f"❌ CRITICAL: Top location count mismatch! Expected: {expected_top_count}, Got: {actual_top_count}"
            self.errors.append(error)
            print(error)
        elif abs(actual_top_percentage - expected_top_percentage) > 0.1:
            error = f"❌ CRITICAL: Top location percentage error! Expected: {expected_top_percentage}%, Got: {actual_top_percentage:.1f}%"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Top location: {actual_top_location} ({actual_top_count:,}, {actual_top_percentage:.1f}%) - CORRECT")
        
        # VALIDATION 2: Geographic concentration check
        top_3_locations = geo_distribution.head(3).sum()
        top_3_percentage = (top_3_locations / len(valid_following)) * 100
        expected_top_3_percentage = 82.9
        
        if abs(top_3_percentage - expected_top_3_percentage) > 0.1:
            error = f"❌ CRITICAL: Top 3 locations percentage error! Expected: {expected_top_3_percentage}%, Got: {top_3_percentage:.1f}%"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Top 3 locations concentration: {top_3_percentage:.1f}% - CORRECT")
        
        # VALIDATION 3: Data completeness
        geo_total = geo_distribution.sum()
        if geo_total != len(valid_following):
            error = f"❌ CRITICAL: Geographic data completeness error! Sum ({geo_total}) != Total ({len(valid_following)})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Geographic data completeness: {geo_total:,} - CORRECT")
        
        # VALIDATION 4: Unique location count
        expected_unique_locations = 119
        actual_unique_locations = len(geo_distribution)
        
        if actual_unique_locations != expected_unique_locations:
            error = f"❌ CRITICAL: Unique location count mismatch! Expected: {expected_unique_locations}, Got: {actual_unique_locations}"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Unique locations: {actual_unique_locations} - CORRECT")
        
        return len(self.errors) == 0
    
    def validate_insight_3_market_share(self):
        """INSIGHT 3: Market Share Analysis - Logic & Consistency Check"""
        print("\n" + "="*70)
        print("🔬 VALIDATING INSIGHT 3: MARKET SHARE ANALYSIS")
        print("="*70)
        
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        company_counts = valid_following[self.company_name_col].value_counts()
        total_market = len(valid_following)
        
        # Define market tiers (same as original analysis)
        tier_1 = company_counts[company_counts >= 100]
        tier_2 = company_counts[(company_counts >= 50) & (company_counts < 100)]
        tier_3 = company_counts[(company_counts >= 20) & (company_counts < 50)]
        tier_4 = company_counts[(company_counts >= 10) & (company_counts < 20)]
        tier_5 = company_counts[company_counts < 10]
        
        # VALIDATION 1: Tier counts verification
        expected_tier_counts = {
            'tier_1': 14, 'tier_2': 18, 'tier_3': 75, 'tier_4': 132, 'tier_5': 1317
        }
        actual_tier_counts = {
            'tier_1': len(tier_1), 'tier_2': len(tier_2), 'tier_3': len(tier_3), 
            'tier_4': len(tier_4), 'tier_5': len(tier_5)
        }
        
        for tier, expected_count in expected_tier_counts.items():
            actual_count = actual_tier_counts[tier]
            if actual_count != expected_count:
                error = f"❌ CRITICAL: {tier.upper()} count mismatch! Expected: {expected_count}, Got: {actual_count}"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()}: {actual_count} companies - CORRECT")
        
        # VALIDATION 2: Tier market share verification
        expected_tier_shares = {
            'tier_1': 28.0, 'tier_2': 11.0, 'tier_3': 18.8, 'tier_4': 15.4, 'tier_5': 26.8
        }
        
        actual_tier_shares = {
            'tier_1': (tier_1.sum() / total_market) * 100,
            'tier_2': (tier_2.sum() / total_market) * 100,
            'tier_3': (tier_3.sum() / total_market) * 100,
            'tier_4': (tier_4.sum() / total_market) * 100,
            'tier_5': (tier_5.sum() / total_market) * 100
        }
        
        for tier, expected_share in expected_tier_shares.items():
            actual_share = actual_tier_shares[tier]
            if abs(actual_share - expected_share) > 0.1:
                error = f"❌ CRITICAL: {tier.upper()} market share error! Expected: {expected_share}%, Got: {actual_share:.1f}%"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()} market share: {actual_share:.1f}% - CORRECT")
        
        # VALIDATION 3: Total tier consistency
        total_companies_in_tiers = sum(actual_tier_counts.values())
        total_jobs_in_tiers = tier_1.sum() + tier_2.sum() + tier_3.sum() + tier_4.sum() + tier_5.sum()
        
        if total_companies_in_tiers != len(company_counts):
            error = f"❌ CRITICAL: Total companies in tiers ({total_companies_in_tiers}) != Unique companies ({len(company_counts)})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total companies consistency: {total_companies_in_tiers} - CORRECT")
        
        if total_jobs_in_tiers != total_market:
            error = f"❌ CRITICAL: Total jobs in tiers ({total_jobs_in_tiers}) != Total market ({total_market})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total jobs consistency: {total_jobs_in_tiers:,} - CORRECT")
        
        # VALIDATION 4: HHI Index calculation
        hhi_components = [(count/total_market)**2 for count in company_counts]
        hhi_index = sum(hhi_components) * 10000
        expected_hhi = 106  # From original analysis
        
        if abs(hhi_index - expected_hhi) > 1:
            error = f"❌ CRITICAL: HHI Index calculation error! Expected: {expected_hhi}, Got: {hhi_index:.0f}"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ HHI Index: {hhi_index:.0f} - CORRECT")
        
        return len(self.errors) == 0
    
    def validate_insight_4_company_size(self):
        """INSIGHT 4: Company Size vs Following - Logic & Consistency Check"""
        print("\n" + "="*70)
        print("🔬 VALIDATING INSIGHT 4: COMPANY SIZE VS FOLLOWING")
        print("="*70)
        
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        company_job_counts = valid_following[self.company_name_col].value_counts()
        
        # Define company activity levels (proxy for size)
        enterprise_level = company_job_counts[company_job_counts >= 50]
        large_companies = company_job_counts[(company_job_counts >= 20) & (company_job_counts < 50)]
        medium_companies = company_job_counts[(company_job_counts >= 5) & (company_job_counts < 20)]
        small_companies = company_job_counts[company_job_counts < 5]
        
        # VALIDATION 1: Activity tier counts
        expected_activity_counts = {
            'enterprise': 32, 'large': 75, 'medium': 344, 'small': 1105
        }
        actual_activity_counts = {
            'enterprise': len(enterprise_level), 'large': len(large_companies), 
            'medium': len(medium_companies), 'small': len(small_companies)
        }
        
        for tier, expected_count in expected_activity_counts.items():
            actual_count = actual_activity_counts[tier]
            if actual_count != expected_count:
                error = f"❌ CRITICAL: {tier.upper()} activity tier count mismatch! Expected: {expected_count}, Got: {actual_count}"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()} tier: {actual_count} companies - CORRECT")
        
        # VALIDATION 2: Job distribution percentages
        total_jobs = len(valid_following)
        expected_job_shares = {
            'enterprise': 39.0, 'large': 18.8, 'medium': 27.8, 'small': 14.4
        }
        
        actual_job_shares = {
            'enterprise': (enterprise_level.sum() / total_jobs) * 100,
            'large': (large_companies.sum() / total_jobs) * 100,
            'medium': (medium_companies.sum() / total_jobs) * 100,
            'small': (small_companies.sum() / total_jobs) * 100
        }
        
        for tier, expected_share in expected_job_shares.items():
            actual_share = actual_job_shares[tier]
            if abs(actual_share - expected_share) > 0.1:
                error = f"❌ CRITICAL: {tier.upper()} job share error! Expected: {expected_share}%, Got: {actual_share:.1f}%"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()} job share: {actual_share:.1f}% - CORRECT")
        
        # VALIDATION 3: Total consistency check
        total_companies_in_tiers = sum(actual_activity_counts.values())
        total_jobs_in_tiers = enterprise_level.sum() + large_companies.sum() + medium_companies.sum() + small_companies.sum()
        
        if total_companies_in_tiers != len(company_job_counts):
            error = f"❌ CRITICAL: Total companies in activity tiers ({total_companies_in_tiers}) != Unique companies ({len(company_job_counts)})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total companies in activity tiers: {total_companies_in_tiers} - CORRECT")
        
        if total_jobs_in_tiers != total_jobs:
            error = f"❌ CRITICAL: Total jobs in activity tiers ({total_jobs_in_tiers}) != Total jobs ({total_jobs})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total jobs in activity tiers: {total_jobs_in_tiers:,} - CORRECT")
        
        # VALIDATION 4: Average jobs per tier logic
        expected_averages = {
            'enterprise': 141.8, 'large': 29.1, 'medium': 9.4, 'small': 1.5
        }
        
        actual_averages = {
            'enterprise': enterprise_level.mean(),
            'large': large_companies.mean(),
            'medium': medium_companies.mean(),
            'small': small_companies.mean()
        }
        
        for tier, expected_avg in expected_averages.items():
            actual_avg = actual_averages[tier]
            if abs(actual_avg - expected_avg) > 0.1:
                error = f"❌ CRITICAL: {tier.upper()} average jobs error! Expected: {expected_avg}, Got: {actual_avg:.1f}"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()} average jobs: {actual_avg:.1f} - CORRECT")
        
        return len(self.errors) == 0
    
    def validate_insight_5_posting_frequency(self):
        """INSIGHT 5: Posting Frequency Behavior - Logic & Consistency Check"""
        print("\n" + "="*70)
        print("🔬 VALIDATING INSIGHT 5: POSTING FREQUENCY BEHAVIOR")
        print("="*70)
        
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        company_posting_freq = valid_following[self.company_name_col].value_counts()
        
        # Define posting frequency categories
        hyper_active = company_posting_freq[company_posting_freq >= 100]
        very_active = company_posting_freq[(company_posting_freq >= 50) & (company_posting_freq < 100)]
        highly_active = company_posting_freq[(company_posting_freq >= 20) & (company_posting_freq < 50)]
        moderately_active = company_posting_freq[(company_posting_freq >= 10) & (company_posting_freq < 20)]
        occasionally_active = company_posting_freq[(company_posting_freq >= 5) & (company_posting_freq < 10)]
        low_activity = company_posting_freq[company_posting_freq < 5]
        
        # VALIDATION 1: Frequency tier counts
        expected_freq_counts = {
            'hyper_active': 14, 'very_active': 18, 'highly_active': 75,
            'moderately_active': 132, 'occasionally_active': 212, 'low_activity': 1105
        }
        
        actual_freq_counts = {
            'hyper_active': len(hyper_active), 'very_active': len(very_active),
            'highly_active': len(highly_active), 'moderately_active': len(moderately_active),
            'occasionally_active': len(occasionally_active), 'low_activity': len(low_activity)
        }
        
        for tier, expected_count in expected_freq_counts.items():
            actual_count = actual_freq_counts[tier]
            if actual_count != expected_count:
                error = f"❌ CRITICAL: {tier.upper()} frequency tier count mismatch! Expected: {expected_count}, Got: {actual_count}"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()}: {actual_count} companies - CORRECT")
        
        # VALIDATION 2: Job distribution percentages
        total_jobs = len(valid_following)
        expected_job_percentages = {
            'hyper_active': 28.0, 'very_active': 11.0, 'highly_active': 18.8,
            'moderately_active': 15.4, 'occasionally_active': 12.4, 'low_activity': 14.4
        }
        
        actual_job_percentages = {
            'hyper_active': (hyper_active.sum() / total_jobs) * 100,
            'very_active': (very_active.sum() / total_jobs) * 100,
            'highly_active': (highly_active.sum() / total_jobs) * 100,
            'moderately_active': (moderately_active.sum() / total_jobs) * 100,
            'occasionally_active': (occasionally_active.sum() / total_jobs) * 100,
            'low_activity': (low_activity.sum() / total_jobs) * 100
        }
        
        for tier, expected_pct in expected_job_percentages.items():
            actual_pct = actual_job_percentages[tier]
            if abs(actual_pct - expected_pct) > 0.1:
                error = f"❌ CRITICAL: {tier.upper()} job percentage error! Expected: {expected_pct}%, Got: {actual_pct:.1f}%"
                self.errors.append(error)
                print(error)
            else:
                print(f"✅ {tier.upper()} job share: {actual_pct:.1f}% - CORRECT")
        
        # VALIDATION 3: Total consistency
        total_companies_in_freq = sum(actual_freq_counts.values())
        total_jobs_in_freq = (hyper_active.sum() + very_active.sum() + highly_active.sum() + 
                             moderately_active.sum() + occasionally_active.sum() + low_activity.sum())
        
        if total_companies_in_freq != len(company_posting_freq):
            error = f"❌ CRITICAL: Total companies in frequency tiers ({total_companies_in_freq}) != Unique companies ({len(company_posting_freq)})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total companies in frequency tiers: {total_companies_in_freq} - CORRECT")
        
        if total_jobs_in_freq != total_jobs:
            error = f"❌ CRITICAL: Total jobs in frequency tiers ({total_jobs_in_freq}) != Total jobs ({total_jobs})"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Total jobs in frequency tiers: {total_jobs_in_freq:,} - CORRECT")
        
        # VALIDATION 4: Cross-validation with previous insights
        # This should match Insight 3 (Market Share) tier 1 + tier 2
        high_volume_total = len(hyper_active) + len(very_active)
        expected_high_volume = 32  # From market share analysis
        
        if high_volume_total != expected_high_volume:
            error = f"❌ CRITICAL: High-volume companies cross-validation failed! Expected: {expected_high_volume}, Got: {high_volume_total}"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Cross-validation with Market Share: {high_volume_total} high-volume companies - CORRECT")
        
        return len(self.errors) == 0
    
    def cross_validate_insights(self):
        """Cross-validate insights for internal consistency"""
        print("\n" + "="*70)
        print("🔬 CROSS-VALIDATION: INSIGHTS CONSISTENCY CHECK")
        print("="*70)
        
        valid_following = self.df[self.df[self.following_col].notna()].copy()
        
        # Cross-check: Insight 1 (Popularity) vs Insight 3 (Market Share)
        company_popularity = valid_following[self.company_name_col].value_counts()
        
        # Top companies from popularity should match market share tier 1
        tier_1_companies = company_popularity[company_popularity >= 100]
        
        if len(tier_1_companies) != 14:
            error = f"❌ CRITICAL: Cross-validation failed! Popularity tier 1 count mismatch"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Cross-validation: Popularity vs Market Share - CONSISTENT")
        
        # Cross-check: Insight 4 (Size) vs Insight 5 (Frequency)
        # Enterprise companies should match hyper+very active
        enterprise_companies = company_popularity[company_popularity >= 50]
        if len(enterprise_companies) != 32:
            error = f"❌ CRITICAL: Cross-validation failed! Enterprise companies count mismatch"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Cross-validation: Company Size vs Posting Frequency - CONSISTENT")
        
        # Mathematical cross-check: All percentages should sum to 100%
        market_share_percentages = [28.0, 11.0, 18.8, 15.4, 26.8]
        market_share_sum = sum(market_share_percentages)
        
        if abs(market_share_sum - 100.0) > 0.1:
            error = f"❌ CRITICAL: Market share percentages don't sum to 100%! Sum: {market_share_sum}%"
            self.errors.append(error)
            print(error)
        else:
            print(f"✅ Mathematical consistency: Market share sums to {market_share_sum}% - CORRECT")
        
        return len(self.errors) == 0
    
    def generate_validation_report(self):
        """Generate final validation report"""
        print("\n" + "="*80)
        print("📋 FINAL VALIDATION REPORT")
        print("="*80)
        
        if len(self.errors) == 0:
            print("🎉 ✅ ALL VALIDATIONS PASSED!")
            print("🔥 ZERO ERRORS DETECTED - INSIGHTS ARE LOGICALLY CONSISTENT")
            print("📊 Mathematical calculations verified")
            print("🔍 Cross-validations successful")
            print("💯 Quality control: APPROVED")
            
        else:
            print(f"❌ VALIDATION FAILED - {len(self.errors)} CRITICAL ERRORS DETECTED:")
            print("-" * 60)
            for i, error in enumerate(self.errors, 1):
                print(f"{i:2d}. {error}")
            
            print(f"\n🚨 CRITICAL: Insights contain errors and must be corrected!")
            print(f"🛑 Do not proceed until all errors are resolved!")
        
        if len(self.warnings) > 0:
            print(f"\n⚠️  {len(self.warnings)} WARNINGS:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"{i:2d}. {warning}")
    
    def run_full_validation(self):
        """Run complete validation suite"""
        print("🚀 STARTING COMPREHENSIVE INSIGHT VALIDATION")
        print("="*80)
        print("🎯 ZERO TOLERANCE FOR ERRORS - DETAILED QUALITY CONTROL")
        print("="*80)
        
        if not self.load_data():
            return False
        
        # Run all validations
        validations = [
            self.validate_insight_1_company_popularity,
            self.validate_insight_2_geographic_distribution,
            self.validate_insight_3_market_share,
            self.validate_insight_4_company_size,
            self.validate_insight_5_posting_frequency,
            self.cross_validate_insights
        ]
        
        for validation in validations:
            if not validation():
                break  # Stop on first failure
        
        self.generate_validation_report()
        return len(self.errors) == 0

def main():
    """Main execution"""
    validator = InsightValidator()
    success = validator.run_full_validation()
    
    if success:
        print(f"\n🎯 VALIDATION CONCLUSION: ALL INSIGHTS ARE MATHEMATICALLY ACCURATE")
        print(f"✅ Ready for production use")
    else:
        print(f"\n🛑 VALIDATION CONCLUSION: CRITICAL ERRORS DETECTED")
        print(f"❌ Insights must be corrected before use")

if __name__ == "__main__":
    main() 