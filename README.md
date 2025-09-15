# EDI Analysis Agent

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
