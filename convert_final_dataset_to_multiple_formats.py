#!/usr/bin/env python3
"""
Convert Final LinkedIn Dataset to Multiple Formats
Converts linkedin_jobs_dataset_insights_completed.csv to .xlsx and .json formats
"""

import pandas as pd
import json
import os
from datetime import datetime

def convert_to_excel():
    """Convert CSV to Excel format with optimization"""
    print("📊 Converting to Excel (.xlsx) format...")
    
    input_file = 'linkedin_jobs_dataset_insights_completed.csv'
    output_file = 'linkedin_jobs_dataset_insights_completed.xlsx'
    
    try:
        # Load the CSV
        print(f"📖 Loading: {input_file}")
        df = pd.read_csv(input_file)
        
        print(f"📊 Dataset: {len(df):,} rows, {len(df.columns)} columns")
        
        # Convert to Excel with optimization
        print("💾 Writing Excel file...")
        
        # Create Excel writer with optimization options
        with pd.ExcelWriter(output_file, engine='openpyxl', options={'remove_timezone': True}) as writer:
            df.to_excel(writer, sheet_name='LinkedIn_Jobs_Data', index=False)
            
            # Get the workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['LinkedIn_Jobs_Data']
            
            # Auto-adjust column widths (limited to reasonable sizes)
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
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

def convert_to_json():
    """Convert CSV to JSON format with proper data type handling"""
    print("\n📊 Converting to JSON format...")
    
    input_file = 'linkedin_jobs_dataset_insights_completed.csv'
    output_file = 'linkedin_jobs_dataset_insights_completed.json'
    
    try:
        # Load the CSV
        print(f"📖 Loading: {input_file}")
        df = pd.read_csv(input_file)
        
        print(f"📊 Dataset: {len(df):,} rows, {len(df.columns)} columns")
        
        # Handle NaN values for JSON compatibility
        print("🔧 Preparing data for JSON...")
        
        # Replace NaN with None for JSON compatibility
        df_clean = df.where(pd.notnull(df), None)
        
        # Convert to JSON with proper formatting
        print("💾 Writing JSON file...")
        
        # Convert to records format (list of dictionaries)
        json_data = df_clean.to_dict('records')
        
        # Create metadata
        metadata = {
            "dataset_info": {
                "name": "LinkedIn Jobs Dataset - Insights Completed",
                "total_records": len(df),
                "total_columns": len(df.columns),
                "export_date": datetime.now().isoformat(),
                "format_version": "1.0",
                "description": "LinkedIn jobs dataset with company URN analysis and business insights completed"
            },
            "column_info": {
                "total_columns": len(df.columns),
                "column_names": list(df.columns),
                "data_types": {col: str(dtype) for col, dtype in df.dtypes.items()}
            }
        }
        
        # Combine metadata and data
        final_json = {
            "metadata": metadata,
            "data": json_data
        }
        
        # Write JSON with proper formatting
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(final_json, f, indent=2, ensure_ascii=False, default=str)
        
        # File size information
        file_size = os.path.getsize(output_file) / (1024*1024)
        print(f"✅ JSON file created: {output_file}")
        print(f"💾 File size: {file_size:.1f} MB")
        
        # JSON structure info
        print(f"📋 JSON structure:")
        print(f"   • metadata: Dataset and column information")
        print(f"   • data: {len(json_data):,} records as array of objects")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating JSON file: {str(e)}")
        return False

def validate_conversions():
    """Validate that all formats contain the same data"""
    print("\n🔍 Validating conversions...")
    
    files = {
        'csv': 'linkedin_jobs_dataset_insights_completed.csv',
        'xlsx': 'linkedin_jobs_dataset_insights_completed.xlsx', 
        'json': 'linkedin_jobs_dataset_insights_completed.json'
    }
    
    try:
        # Load CSV
        df_csv = pd.read_csv(files['csv'])
        
        # Load Excel
        df_xlsx = pd.read_excel(files['xlsx'], sheet_name='LinkedIn_Jobs_Data')
        
        # Load JSON
        with open(files['json'], 'r', encoding='utf-8') as f:
            json_content = json.load(f)
        df_json = pd.DataFrame(json_content['data'])
        
        # Compare shapes
        shapes = {
            'csv': df_csv.shape,
            'xlsx': df_xlsx.shape,
            'json': df_json.shape
        }
        
        print(f"📊 Data shapes comparison:")
        for format_name, shape in shapes.items():
            print(f"   • {format_name.upper()}: {shape[0]:,} rows × {shape[1]} columns")
        
        # Check if all shapes are the same
        if len(set(shapes.values())) == 1:
            print(f"✅ All formats have identical dimensions!")
            
            # Check file sizes
            print(f"\n💾 File sizes:")
            for format_name, file_path in files.items():
                if os.path.exists(file_path):
                    size_mb = os.path.getsize(file_path) / (1024*1024)
                    print(f"   • {format_name.upper()}: {size_mb:.1f} MB")
            
            return True
        else:
            print(f"❌ Shapes don't match across formats!")
            return False
            
    except Exception as e:
        print(f"❌ Error during validation: {str(e)}")
        return False

def generate_format_summary():
    """Generate summary of available formats"""
    print("\n" + "="*60)
    print("📋 FINAL DATASET - AVAILABLE FORMATS")
    print("="*60)
    
    files = [
        ('CSV', 'linkedin_jobs_dataset_insights_completed.csv', 'Standard comma-separated values'),
        ('Excel', 'linkedin_jobs_dataset_insights_completed.xlsx', 'Microsoft Excel format with formatting'),
        ('JSON', 'linkedin_jobs_dataset_insights_completed.json', 'JavaScript Object Notation with metadata')
    ]
    
    print(f"📊 Dataset: LinkedIn Jobs - Company Insights Completed")
    print(f"📅 Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"")
    
    for format_name, filename, description in files:
        if os.path.exists(filename):
            size_mb = os.path.getsize(filename) / (1024*1024)
            print(f"✅ {format_name:<8} | {filename:<45} | {size_mb:6.1f} MB | {description}")
        else:
            print(f"❌ {format_name:<8} | {filename:<45} | Missing | {description}")
    
    print(f"\n🎯 Recommended Usage:")
    print(f"   • CSV: Data analysis, Python/R processing")
    print(f"   • Excel: Business reporting, manual review")
    print(f"   • JSON: API integration, web applications")

def main():
    """Main execution function"""
    print("🚀 LinkedIn Dataset - Multi-Format Conversion")
    print("="*60)
    print("📊 Converting final insights-completed dataset to multiple formats")
    print("")
    
    # Check if source file exists
    source_file = 'linkedin_jobs_dataset_insights_completed.csv'
    if not os.path.exists(source_file):
        print(f"❌ Source file not found: {source_file}")
        return
    
    success_count = 0
    
    # Convert to Excel
    if convert_to_excel():
        success_count += 1
    
    # Convert to JSON
    if convert_to_json():
        success_count += 1
    
    # Validate conversions
    if success_count == 2:
        if validate_conversions():
            print(f"\n🎉 SUCCESS: All format conversions completed successfully!")
        else:
            print(f"\n⚠️  WARNING: Conversions completed but validation failed!")
    else:
        print(f"\n❌ ERROR: Only {success_count}/2 conversions successful!")
    
    # Generate summary
    generate_format_summary()

if __name__ == "__main__":
    main() 