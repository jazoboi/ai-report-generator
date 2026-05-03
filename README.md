# AI-Assisted Automated Report Generator

> Django tool for generating professional Word/PDF reports using AI-drafted content and organizational templates.

## Role
**Full-Stack Developer** — Built the Django backend, template engine, and AI integration.

## Overview
Django-based tool that allows users to select parameters and auto-generate professional Word/PDF reports using AI-drafted content and organizational templates.

## Architecture
```
User Input (Web Form) → Parameter Extraction
                              ↓
              Template Selection → AI Content Drafter (GPT-4o)
                                        ↓
                           python-docx Assembly → Quality Checks
                                                       ↓
                                              DOCX / PDF Output
```

## Key Features
- **Template Engine** — 12+ organizational report templates
- **AI Content Drafting** — GPT-4o generates section content from parameters
- **Dynamic Sections** — Conditional sections based on report type and scope
- **Quality Scoring** — Readability, completeness, and compliance scoring
- **Batch Generation** — Generate multiple reports with parameter sets

## Tech Stack
`Django` · `Python` · `python-docx` · `OpenAI API` · `Report Generation`

## Impact
- Generates reports in **~30 seconds** (vs. 2-4 hours manually)
- **180+ reports/month** across 12 templates
- **95% user satisfaction** score

## Project Structure
```
src/
├── report_builder.py     # Core report assembly engine
├── ai_drafter.py         # AI content generation
├── template_manager.py   # Template selection & configuration
├── quality_scorer.py     # Report quality assessment
└── views.py              # Django views & API endpoints
templates/
└── base_report.docx      # Template files
```

## License
MIT
