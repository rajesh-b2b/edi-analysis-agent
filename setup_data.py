#!/usr/bin/env python3
"""
Setup sample data for EDI Analysis Agent
Creates CSV error file and EDI sample files

Usage: python setup_data.py
"""

import csv
from pathlib import Path


def create_error_csv():
    """Create sample errors CSV file"""
    print("Creating sample_errors.csv...")
    
    # Sample error records
    errors = [
        {
            'invoice_id': 'INV-98765',
            'vendor_name': 'ACME Corporation',
            'error_type': 'Missing Invoice Number',
            'error_description': 'BIG02 segment missing invoice number field',
            'edi_file_path': 'acme_inv_98765.edi',
            'amount': '88.75',
            'date_processed': '2025-09-08',
            'status': 'pending'
        },
        {
            'invoice_id': 'INV-12345',
            'vendor_name': 'Beta Systems Inc',
            'error_type': 'Missing Invoice Number', 
            'error_description': 'BIG02 segment has empty invoice number',
            'edi_file_path': 'beta_inv_12345.edi',
            'amount': '156.00',
            'date_processed': '2025-09-08',
            'status': 'pending'
        }
    ]
    
    # Write CSV file
    with open('sample_errors.csv', 'w', newline='', encoding='utf-8') as file:
        fieldnames = ['invoice_id', 'vendor_name', 'error_type', 'error_description', 
                     'edi_file_path', 'amount', 'date_processed', 'status']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(errors)
    
    print("✓ Created sample_errors.csv with 2 error records")


def create_edi_files():
    """Create sample EDI files"""
    print("Creating sample EDI files...")
    
    # Create edi_files directory
    edi_dir = Path('edi_files')
    edi_dir.mkdir(exist_ok=True)
    
    # EDI File 1 - Has REF*IA reference number
    edi_1 = """ISA*00*          *01*          *ZZ*ACMECORP       *ZZ*MYSYSTEM       *250908*1403*U*00501*000000001*0*P*>~
GS*IN*ACMECORP*MYSYSTEM*20250908*1403*1*X*005010~
ST*810*0001~
BIG*20250908**20250908*~
REF*IA*98765~
N1*BT*ACME CORP*92*123456789~
ITD*05*3*****30~
DTM*003*20250908~
IT1*001*5*EA*12.50**VN*WIDGET001~
IT1*002*3*EA*8.75**VN*GADGET002~
TDS*8875~
CTT*2~
SE*13*0001~
GE*1*1~
IEA*1*000000001~"""
    
    # EDI File 2 - No REF*IA reference (will use fallback)
    edi_2 = """ISA*00*          *01*          *ZZ*BETASYS        *ZZ*MYSYSTEM       *250908*1404*U*00501*000000002*0*P*>~
GS*IN*BETASYS*MYSYSTEM*20250908*1404*2*X*005010~
ST*810*0002~
BIG*20250908**20250908*~
N1*BT*BETA SYSTEMS INC*92*987654321~
ITD*05*3*****30~
DTM*003*20250908~
IT1*001*8*EA*19.50**VN*SERVICE001~
TDS*15600~
CTT*1~
SE*10*0002~
GE*1*2~
IEA*1*000000002~"""
    
    # Write EDI files
    with open(edi_dir / 'acme_inv_98765.edi', 'w', encoding='utf-8') as f:
        f.write(edi_1)
    
    with open(edi_dir / 'beta_inv_12345.edi', 'w', encoding='utf-8') as f:
        f.write(edi_2)
    
    print(f"✓ Created 2 EDI files in {edi_dir}/")


def create_readme():
    """Create README file"""
    print("Creating README.md...")
    
    readme = """# EDI Analysis Agent

Process EDI invoice errors and generate corrections automatically.

## Quick Start

1. **Setup sample data:**
   ```bash
   python setup_data.py
   ```

2. **Run the agent:**
   ```bash
   python main.py
   ```

## Files Created

- `sample_errors.csv` - Error records (simulates database)
- `edi_files/` - Directory with sample EDI files
- Correction output: `correction_*.json`

## Current Features

- Process missing BIG02 (invoice number) errors
- Generate invoice IDs from REF*IA references
- Fallback to vendor name + date
- Output correction JSON payloads

## Example Output

```json
{
  "invoice_id": "98765-AI",
  "vendor": "ACME Corporation",
  "corrections": [
    {
      "field": "BIG02",
      "corrected_value": "98765-AI",
      "confidence": 0.9
    }
  ]
}
```

## Project Structure

```
edi-analysis-agent/
├── main.py              # Main application
├── setup_data.py        # Creates sample data
├── sample_errors.csv    # Error data
├── edi_files/          # EDI file archive
│   ├── acme_inv_98765.edi
│   └── beta_inv_12345.edi
└── README.md           # This file
```
"""
    
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(readme)
    
    print("✓ Created README.md")


def main():
    """Setup all sample data"""
    print("EDI Analysis Agent - Sample Data Setup")
    print("=" * 40)
    print()
    
    create_error_csv()
    create_edi_files()
    create_readme()
    
    print()
    print("Setup complete! Next steps:")
    print("1. Run: python main.py")
    print("2. Check generated correction JSON files")


if __name__ == "__main__":
    main()