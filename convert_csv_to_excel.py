import pandas as pd
import os
from datetime import datetime

def convert_csv_to_excel():
    """Convert final cleaned CSV to Excel format"""
    
    print("📊 CSV TO EXCEL CONVERSION")
    print("="*50)
    
    # Input and output files
    csv_file = 'linkedin_jobs_dataset_final_cleaned.csv'
    excel_file = 'linkedin_jobs_dataset_final_cleaned.xlsx'
    
    # Check if CSV exists
    if not os.path.exists(csv_file):
        print(f"❌ Error: {csv_file} not found!")
        return
    
    # Get CSV file info
    csv_size = os.path.getsize(csv_file) / (1024*1024)
    print(f"📁 Input File: {csv_file}")
    print(f"💾 CSV Size: {csv_size:.2f} MB")
    
    # Load CSV
    print(f"\n🔄 Loading CSV file...")
    try:
        df = pd.read_csv(csv_file)
        print(f"✅ CSV loaded successfully!")
        print(f"   • Rows: {df.shape[0]:,}")
        print(f"   • Columns: {df.shape[1]}")
        
        # Display some column info
        print(f"\n📋 Dataset Info:")
        print(f"   • Memory usage: {df.memory_usage(deep=True).sum() / (1024*1024):.1f} MB")
        print(f"   • Data types: {df.dtypes.value_counts().to_dict()}")
        
        # Check for the new boolean column
        if 'has_companySlogan' in df.columns:
            print(f"   • Boolean column detected: has_companySlogan")
            print(f"   • True values: {df['has_companySlogan'].sum():,}")
            print(f"   • False values: {(~df['has_companySlogan']).sum():,}")
        
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return
    
    # Convert to Excel
    print(f"\n🔄 Converting to Excel...")
    try:
        # Create Excel writer with optimization
        with pd.ExcelWriter(excel_file, 
                          engine='openpyxl') as writer:
            
            # Write main dataset
            df.to_excel(writer, 
                       sheet_name='LinkedIn_Jobs_Dataset', 
                       index=False,
                       freeze_panes=(1, 0))  # Freeze header row
            
            # Create summary sheet
            summary_data = {
                'Metric': [
                    'Total Records',
                    'Total Columns', 
                    'File Size (MB)',
                    'Creation Date',
                    'Analysis Phase',
                    'Has Company Slogan (True)',
                    'Has Company Slogan (False)',
                    'Company Slogan Coverage'
                ],
                'Value': [
                    f"{df.shape[0]:,}",
                    f"{df.shape[1]}",
                    f"{csv_size:.2f}",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Phase 42 - Company Slogan Analysis",
                    f"{df['has_companySlogan'].sum():,}" if 'has_companySlogan' in df.columns else "N/A",
                    f"{(~df['has_companySlogan']).sum():,}" if 'has_companySlogan' in df.columns else "N/A",
                    f"{(df['has_companySlogan'].sum() / len(df) * 100):.1f}%" if 'has_companySlogan' in df.columns else "N/A"
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, 
                               sheet_name='Dataset_Summary', 
                               index=False)
            
            # Create column info sheet
            column_info = pd.DataFrame({
                'Column_Name': df.columns,
                'Data_Type': df.dtypes.astype(str),
                'Non_Null_Count': df.count(),
                'Null_Count': df.isnull().sum(),
                'Null_Percentage': (df.isnull().sum() / len(df) * 100).round(2)
            })
            
            column_info.to_excel(writer, 
                               sheet_name='Column_Info', 
                               index=False)
            
        print(f"✅ Excel conversion completed!")
        
    except Exception as e:
        print(f"❌ Error during Excel conversion: {e}")
        return
    
    # Get Excel file info
    if os.path.exists(excel_file):
        excel_size = os.path.getsize(excel_file) / (1024*1024)
        print(f"\n📊 CONVERSION RESULTS:")
        print(f"   📁 Output File: {excel_file}")
        print(f"   💾 Excel Size: {excel_size:.2f} MB")
        print(f"   📈 Size Ratio: {excel_size/csv_size:.1f}x")
        print(f"   📋 Sheets Created:")
        print(f"      • LinkedIn_Jobs_Dataset (main data)")
        print(f"      • Dataset_Summary (overview)")
        print(f"      • Column_Info (column details)")
        
        # Compression efficiency
        compression_ratio = (csv_size - excel_size) / csv_size * 100
        if compression_ratio > 0:
            print(f"   🗜️  Size Reduction: {compression_ratio:.1f}%")
        else:
            print(f"   📦 Size Increase: {abs(compression_ratio):.1f}%")
            
        print(f"\n✅ CONVERSION SUCCESSFUL!")
        print(f"🎯 Excel file ready for analysis and sharing!")
        
    else:
        print(f"❌ Excel file not created!")

if __name__ == "__main__":
    convert_csv_to_excel() 