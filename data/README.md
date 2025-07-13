# Data Directory

This directory contains documents for ingestion into SiteGPT.

## Structure

- `siteA_docs/` - Documents specific to Site A
- `siteB_docs/` - Documents specific to Site B (when added)
- `global_docs/` - Company-wide documents

## Adding Documents

1. Place PDF, TXT, or MD files in the appropriate directory
2. Run the ingestion script: `python scripts/ingest_documents.py`
3. Documents will be processed and stored in the vector database

## Sample Documents

For testing, create the following:

### Site A Safety Manual (`siteA_docs/safety_manual.txt`)
```
Site A Safety Manual

1. Emergency Procedures

Emergency Power Shutdown:
The emergency power switch is located on the north wall...
```

### Company Policies (`global_docs/company_policies.txt`)
```
Company-Wide Bitcoin Mining Policies

1. Operational Standards
...
```