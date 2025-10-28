import pandas as pd

def quick_redundancy_check():
    """Manuel redundancy check"""
    
    print("🔍 MANUAL REDUNDANCY CHECK")
    print("="*50)
    
    df = pd.read_csv('linkedin_jobs_dataset_location_cleaned.csv')
    
    name_col = 'jobWorkplaceTypes/0/localizedName'
    desc_col = 'jobWorkplaceTypes/0/localizedDescription'
    
    # Unique combinations check
    combinations = df[[name_col, desc_col]].drop_duplicates()
    print(f"Unique combinations: {len(combinations)}")
    print("\nAll combinations:")
    for idx, row in combinations.iterrows():
        name = row[name_col] if pd.notna(row[name_col]) else 'NULL'
        desc = row[desc_col] if pd.notna(row[desc_col]) else 'NULL'
        print(f"  {name} → {desc}")
    
    # Check if it's 1:1 mapping
    name_counts = df[name_col].value_counts()
    desc_counts = df[desc_col].value_counts()
    
    print(f"\nName unique count: {df[name_col].nunique()}")
    print(f"Description unique count: {df[desc_col].nunique()}")
    
    # Perfect mapping verification
    mapping_dict = {}
    for idx, row in df.iterrows():
        name = row[name_col] if pd.notna(row[name_col]) else 'NULL'
        desc = row[desc_col] if pd.notna(row[desc_col]) else 'NULL'
        
        if name not in mapping_dict:
            mapping_dict[name] = desc
        elif mapping_dict[name] != desc:
            print(f"⚠️ INCONSISTENT MAPPING: {name}")
            return False
    
    print(f"\n✅ PERFECT 1:1 MAPPING CONFIRMED!")
    print(f"Every localizedName has exactly one localizedDescription")
    print(f"This is REDUNDANT data - Description is just expanded Name")
    
    return True

if __name__ == "__main__":
    quick_redundancy_check() 