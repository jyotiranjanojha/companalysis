# Agentic RAG Pipeline - Competitive Intelligence

An end-to-end Agentic RAG pipeline that accepts a company name, validates it, identifies competitors, retrieves intelligence from internal knowledge base or web, and generates a structured Competitive Analysis Report.

## Architecture

The pipeline is implemented as a **LangGraph state machine** with the following stages:

| Stage | Node | Description |
|-------|------|-------------|
| 1 | `validate_company` | Web heuristics + LLM gate to confirm the company exists |
| 2 | `identify_sector` | Multi-strategy web search + pattern matching to classify industry |
| 3 | `identify_competitors` | Competitor discovery via web search + ranked extraction |
| 4 | `retrieve_from_kb` | Semantic search over internal ChromaDB knowledge base |
| 5 | `grade_retrieval` | Deterministic coverage check: SUFFICIENT -> KB path, INSUFFICIENT -> web fallback |
| 6a | `gather_strategy_data` | Fallback only -- live Tavily web search for each entity |
| 6b | `generate_report` | LLM synthesis of the Competitor Comparison Report |

## Technologies Used

| Component | Technology |
|-----------|------------|
| Orchestration | LangGraph |
| Vector Database | ChromaDB |
| Web Search | Tavily API |
| Local LLM | Ollama (llama3.2) |
| PDF Processing | PyPDF2 |

## Project Structure

```
Week7_CoreConceptsOfAgenticAISystems/
├── main.py                 # Entry point
├── pipeline.py             # LangGraph state machine
├── company_validator.py    # Company validation logic
├── knowledge_base.py       # Internal KB with ChromaDB
├── coverage_grader.py      # Deterministic coverage check
├── web_searcher.py         # Tavily API integration
├── report_synthesizer.py   # Ollama/OpenAI report generation
├── test_pipeline.py        # Unit tests
├── corpus_pdfs/            # Internal strategy documents
│   ├── amazon_strategic_overview_2024.pdf
│   ├── apple_brand_product_strategy_2024.pdf
│   ├── cloud_services_market_analysis_2024.pdf
│   ├── google_market_strategy_2024.pdf
│   ├── microsoft_competitive_position_2024.pdf
│   └── tech_sector_competitive_landscape_q4_2024.pdf
├── requirements.txt        # Python dependencies
└── .env                    # API keys (not in git)
```

## Prerequisites

1. **Python 3.10+**
2. **Ollama** - Install from https://ollama.com/download
3. **Tavily API Key** - Get from https://tavily.com

## Installation

1. Clone the repository:
```bash
git clone https://github.com/jyotiranjanojha/companalysis.git
cd companalysis
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Pull the Ollama model:
```bash
ollama pull llama3.2
```

4. Create `.env` file with your API keys:
```
TAVILY_API_KEY=your_tavily_api_key_here
```

## Usage

Run the pipeline:
```bash
python main.py
```

Enter a company name when prompted (e.g., Apple, Microsoft, NVIDIA, Amazon).

## Pipeline Flow

```
Input: Company Name
        │
        ▼
┌─────────────────┐
│ validate_company │ ← Web search + LLM verification
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  identify_sector │ ← Multi-strategy web search
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ identify_competitors│ ← Web search + LLM extraction
└────────┬────────────┘
         │
         ▼
┌─────────────────┐
│ retrieve_from_kb │ ← ChromaDB semantic search
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ grade_retrieval  │ ← Deterministic coverage check
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
SUFFICIENT  INSUFFICIENT
    │         │
    │         ▼
    │  ┌──────────────────────┐
    │  │ gather_strategy_data │ ← Tavily web search
    │  └──────────┬───────────┘
    │             │
    ▼             ▼
┌─────────────────────┐
│   generate_report   │ ← Ollama LLM synthesis
└─────────────────────┘
         │
         ▼
Output: Competitive Analysis Report
```

## Example Output

**Company:** NVIDIA Corporation
**Sector:** Technology
**Competitors:** Google, AMD, Amazon, Microsoft, Broadcom
**Coverage Score:** 80/100
**Source:** Internal Knowledge Base

The pipeline generates a comprehensive report including:
- Executive Summary
- Company Overview
- Competitive Landscape Analysis
- Competitive Advantages & Vulnerabilities
- Market Dynamics
- Strategic Implications

## Supported Companies

Apple, Microsoft, Google, Amazon, Tesla, NVIDIA, Meta, Netflix, Salesforce, Intel

## License

Educational use only.
