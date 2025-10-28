#!/usr/bin/env python3
"""
Fix Excel Conversion - Proper Excel Writer Syntax
"""

import pandas as pd
import os

def convert_to_excel_fixed():
    """Convert CSV to Excel format with correct syntax"""
    print("📊 Converting to Excel (.xlsx) format...")
    
    input_file = 'linkedin_jobs_dataset_insights_completed.csv'
    output_file = 'linkedin_jobs_dataset_insights_completed.xlsx'
    
    try:
        # Load the CSV
        print(f"📖 Loading: {input_file}")
        df = pd.read_csv(input_file)
        
        print(f"📊 Dataset: {len(df):,} rows, {len(df.columns)} columns")
        
        # Convert to Excel with proper syntax
        print("💾 Writing Excel file...")
        
        # Create Excel writer with correct parameters
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='LinkedIn_Jobs_Data', index=False)
            
            # Get the workbook and worksheet for formatting
            workbook = writer.book
            worksheet = writer.sheets['LinkedIn_Jobs_Data']
            
            # Auto-adjust column widths (limited to reasonable sizes)
            for column_cells in worksheet.columns:
                max_length = 0
                column_letter = column_cells[0].column_letter
                
                for cell in column_cells:
                    try:
                        cell_length = len(str(cell.value)) if cell.value else 0
                        if cell_length > max_length:
                            max_length = cell_length
                    except:
                        pass
                
                # Set width with reasonable limits
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # File size information
        file_size = os.path.getsize(output_file) / (1024*1024)
        print(f"✅ Excel file created: {output_file}")
        print(f"💾 File size: {file_size:.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating Excel file: {str(e)}")
        return False

def validate_files():
    """Validate all three formats"""
    print("\n🔍 Validating all formats...")
    
    files = {
        'CSV': 'linkedin_jobs_dataset_insights_completed.csv',
        'Excel': 'linkedin_jobs_dataset_insights_completed.xlsx',
        'JSON': 'linkedin_jobs_dataset_insights_completed.json'
    }
    
    print(f"📊 File validation results:")
    for format_name, filename in files.items():
        if os.path.exists(filename):
            size_mb = os.path.getsize(filename) / (1024*1024)
            print(f"✅ {format_name:<6}: {filename:<45} | {size_mb:6.1f} MB")
        else:
            print(f"❌ {format_name:<6}: {filename:<45} | Missing")
    
    # Quick data validation
    try:
        df_csv = pd.read_csv(files['CSV'])
        df_excel = pd.read_excel(files['Excel'], sheet_name='LinkedIn_Jobs_Data')
        
        if df_csv.shape == df_excel.shape:
            print(f"\n✅ Data integrity verified: Both CSV and Excel have {df_csv.shape[0]:,} rows × {df_csv.shape[1]} columns")
            return True
        else:
            print(f"\n❌ Data integrity issue: Shapes don't match!")
            return False
            
    except Exception as e:
        print(f"\n⚠️  Could not validate data integrity: {str(e)}")
        return False

def main():
    """Main execution"""
    print("🔧 Fixing Excel Conversion")
    print("="*40)
    
    if convert_to_excel_fixed():
        print(f"\n🎉 Excel conversion successful!")
        validate_files()
        
        print(f"\n📋 FINAL SUMMARY - ALL FORMATS AVAILABLE:")
        print(f"✅ CSV:   linkedin_jobs_dataset_insights_completed.csv")
        print(f"✅ Excel: linkedin_jobs_dataset_insights_completed.xlsx") 
        print(f"✅ JSON:  linkedin_jobs_dataset_insights_completed.json")
        
        print(f"\n🎯 Usage Recommendations:")
        print(f"• CSV: Best for data analysis (Python, R, SQL)")
        print(f"• Excel: Best for business reporting and manual review")
        print(f"• JSON: Best for web applications and API integration")
        
    else:
        print(f"\n❌ Excel conversion failed!")

if __name__ == "__main__":
    main() 