#!/usr/bin/env python3
"""
Delete company/followingState/entityUrn column after completing business insights analysis
"""

import pandas as pd
import os

def delete_following_state_column():
    """Delete the followingState column from the dataset"""
    
    print("🗑️  Removing company/followingState/entityUrn column from dataset...")
    
    # Load the dataset
    input_file = 'linkedin_jobs_dataset_final_cleaned.csv'
    output_file = 'linkedin_jobs_dataset_insights_completed.csv'
    
    print(f"📖 Loading: {input_file}")
    df = pd.read_csv(input_file)
    
    print(f"📊 Original dataset: {len(df):,} rows, {len(df.columns)} columns")
    print(f"💾 File size: {os.path.getsize(input_file) / (1024*1024):.1f} MB")
    
    # Column to delete
    column_to_delete = 'company/followingState/entityUrn'
    
    if column_to_delete in df.columns:
        # Check column info before deletion
        non_null_count = df[column_to_delete].notna().sum()
        null_count = df[column_to_delete].isna().sum()
        
        print(f"\n🔍 Column '{column_to_delete}' analysis:")
        print(f"   • Non-null values: {non_null_count:,} ({non_null_count/len(df)*100:.1f}%)")
        print(f"   • Null values: {null_count:,} ({null_count/len(df)*100:.1f}%)")
        
        # Delete the column
        df = df.drop(columns=[column_to_delete])
        print(f"✅ Column '{column_to_delete}' successfully deleted!")
        
        # Save the cleaned dataset
        df.to_csv(output_file, index=False)
        
        print(f"\n📊 Updated dataset: {len(df):,} rows, {len(df.columns)} columns")
        print(f"💾 New file size: {os.path.getsize(output_file) / (1024*1024):.1f} MB")
        print(f"📁 Saved as: {output_file}")
        
        # Memory reduction calculation
        original_size = os.path.getsize(input_file)
        new_size = os.path.getsize(output_file)
        size_reduction = ((original_size - new_size) / original_size) * 100
        
        print(f"\n💡 Storage optimization:")
        print(f"   • Size reduction: {size_reduction:.1f}%")
        print(f"   • Space saved: {(original_size - new_size) / (1024*1024):.1f} MB")
        
        # Show remaining company-related columns
        company_columns = [col for col in df.columns if 'company' in col.lower()]
        print(f"\n🏢 Remaining company-related columns ({len(company_columns)}):")
        for i, col in enumerate(company_columns[:10], 1):  # Show first 10
            print(f"   {i:2d}. {col}")
        if len(company_columns) > 10:
            print(f"   ... and {len(company_columns)-10} more")
            
        return True
        
    else:
        print(f"❌ Column '{column_to_delete}' not found in dataset!")
        print(f"Available columns containing 'following': {[col for col in df.columns if 'following' in col.lower()]}")
        return False

def main():
    """Main execution"""
    print("🚀 LinkedIn Dataset - Following State Column Deletion")
    print("=" * 60)
    
    success = delete_following_state_column()
    
    if success:
        print(f"\n✅ TASK COMPLETED SUCCESSFULLY!")
        print(f"📈 Business insights analysis completed")
        print(f"🗑️  Following state column removed")
        print(f"💾 Dataset optimized and ready for next phase")
    else:
        print(f"\n❌ Task failed - please check column names")

if __name__ == "__main__":
    main() 