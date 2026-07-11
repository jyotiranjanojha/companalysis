"""
Internal Competitive Intelligence Knowledge Base.
Contains strategy documents, analyst reports, and positioning memos.
Supports loading from PDF files in the corpus_pdfs folder.
"""

import os
from pathlib import Path

try:
    from PyPDF2 import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# Directory containing PDF files
PDF_DIR = Path(__file__).parent / "corpus_pdfs"

# Map PDF filenames to company names
PDF_COMPANY_MAPPING = {
    "amazon_strategic_overview_2024.pdf": "Amazon",
    "apple_brand_product_strategy_2024.pdf": "Apple",
    "cloud_services_market_analysis_2024.pdf": "Cloud Services",
    "google_market_strategy_2024.pdf": "Google",
    "microsoft_competitive_position_2024.pdf": "Microsoft",
    "tech_sector_competitive_landscape_q4_2024.pdf": "Technology Sector"
}


# Built-in knowledge base documents
KNOWLEDGE_BASE = [
    {
        "id": "doc_001",
        "title": "Apple Inc. - Competitive Landscape Analysis Q1 2026",
        "company": "Apple",
        "content": """Apple Inc. maintains strong market position in premium smartphones and personal computing.
Market share: 27% global smartphone market, 55% US premium segment.
Key strengths: Ecosystem lock-in, brand loyalty, services revenue growth.
Services revenue reached $25B quarterly, up 16% YoY.
Main competitive threats from Samsung in hardware and Google in AI/ML capabilities.
Apple Intelligence platform represents strategic bet on on-device AI.""",
        "source": "Internal Strategy Team",
        "date": "2026-01-15",
        "type": "analyst_report"
    },
    {
        "id": "doc_002",
        "title": "Microsoft - Cloud and AI Strategy Assessment",
        "company": "Microsoft",
        "content": """Microsoft Azure cloud revenue growing at 29% YoY, reaching $38B annually.
Copilot integration across Office 365 driving enterprise AI adoption.
GitHub Copilot has 2M+ paid subscribers.
Competitive position: Strong in enterprise, weak in consumer mobile.
Threats: Google Cloud gaining share, AWS maintaining leadership.
Strategic focus: AI-first approach with OpenAI partnership.""",
        "source": "Internal Strategy Team",
        "date": "2026-02-01",
        "type": "positioning_memo"
    },
    {
        "id": "doc_003",
        "title": "Google/Alphabet - Search and Cloud Competitive Analysis",
        "company": "Google",
        "content": """Google maintains 92% global search market share.
Google Cloud growing at 28% YoY, reaching $42B annual run rate.
Gemini AI model competing directly with OpenAI's GPT-4.
Android ecosystem serves 3B+ active devices.
Threats: Regulatory pressure in EU/US, Microsoft AI integration in Bing.
YouTube ad revenue: $31B in 2025, growing 15% YoY.""",
        "source": "Internal Strategy Team",
        "date": "2026-01-20",
        "type": "analyst_report"
    },
    {
        "id": "doc_004",
        "title": "Amazon - E-commerce and AWS Market Position",
        "company": "Amazon",
        "content": """AWS remains cloud market leader with 31% share vs Azure 25%, Google 11%.
E-commerce North America revenue: $220B annually.
Prime membership: 200M+ global subscribers.
Competitive threats: Walmart in retail, Microsoft/Google in cloud.
AI investments: $15B+ annually in custom AI chips (Trainium, Inferentia).
Strategic priority: Reducing delivery times and expanding same-day delivery.""",
        "source": "Internal Strategy Team",
        "date": "2026-02-10",
        "type": "analyst_report"
    },
    {
        "id": "doc_005",
        "title": "NVIDIA - Semiconductor Dominance Analysis",
        "company": "NVIDIA",
        "content": """NVIDIA controls 80%+ of AI training chip market.
Data center revenue: $47B in 2025, up 120% YoY.
H100/H200 GPUs remain industry standard for AI training.
CUDA software ecosystem creates significant switching costs.
Competitive threats: AMD MI300X gaining traction, Intel Gaudi, custom chips from Google/Amazon.
Strategic risk: Customer concentration (large cloud providers).""",
        "source": "Internal Strategy Team",
        "date": "2026-01-25",
        "type": "pricing_sheet"
    },
    {
        "id": "doc_006",
        "title": "Tesla - EV Market Competitive Landscape",
        "company": "Tesla",
        "content": """Tesla global EV market share: 18% (down from 23% in 2024).
Model Y remains world's best-selling vehicle.
FSD (Full Self-Driving) technology advancing but facing regulatory hurdles.
Competitive threats: BYD dominating China market, legacy OEMs accelerating EV plans.
Energy storage business growing 40% YoY.
Strategic focus: Robotaxi launch planned for 2026.""",
        "source": "Internal Strategy Team",
        "date": "2026-02-05",
        "type": "positioning_memo"
    }
]


def extract_text_from_pdf(pdf_path):
    """
    Extracts text content from a PDF file.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text content
    """
    if not PDF_AVAILABLE:
        return "PDF parsing library not available. Install PyPDF2."
    
    try:
        reader = PdfReader(pdf_path)
        text = ""
        
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"


def load_pdfs_from_directory(pdf_dir=None):
    """
    Loads all PDF files from the specified directory.
    
    Args:
        pdf_dir (str): Path to PDF directory (uses default if None)
        
    Returns:
        list: Documents loaded from PDFs
    """
    if pdf_dir is None:
        pdf_dir = PDF_DIR
    else:
        pdf_dir = Path(pdf_dir)
    
    if not pdf_dir.exists():
        print(f"PDF directory not found: {pdf_dir}")
        return []
    
    pdf_documents = []
    
    for pdf_file in pdf_dir.glob("*.pdf"):
        print(f"Loading PDF: {pdf_file.name}")
        
        content = extract_text_from_pdf(pdf_file)
        
        # Get company name from mapping or filename
        company = PDF_COMPANY_MAPPING.get(pdf_file.name, pdf_file.stem.split("_")[0].title())
        
        doc = {
            "id": f"pdf_{pdf_file.stem}",
            "title": pdf_file.stem.replace("_", " ").title(),
            "company": company,
            "content": content,
            "source": f"PDF: {pdf_file.name}",
            "date": "2024",
            "type": "pdf_document"
        }
        
        pdf_documents.append(doc)
        print(f"  Loaded: {doc['title']} ({len(content)} chars)")
    
    return pdf_documents


def get_all_documents():
    """
    Returns all documents including PDFs from the corpus directory.
    
    Returns:
        list: All KB documents
    """
    # Start with built-in documents
    all_docs = KNOWLEDGE_BASE.copy()
    
    # Load PDFs if directory exists
    pdf_docs = load_pdfs_from_directory()
    all_docs.extend(pdf_docs)
    
    return all_docs


def search_knowledge_base(company_name, query=None):
    """
    Searches the internal knowledge base for relevant documents.
    
    Args:
        company_name (str): Target company name
        query (str, optional): Additional search query
        
    Returns:
        list: Relevant documents from the KB
    """
    normalized_company = company_name.strip().lower() if company_name else ""
    
    # Get all documents (including PDFs)
    all_docs = get_all_documents()
    
    results = []
    for doc in all_docs:
        # Check if company name matches (partial match for PDFs)
        doc_company = doc.get("company", "").lower()
        doc_content = doc.get("content", "").lower()
        doc_title = doc.get("title", "").lower()
        
        if (normalized_company in doc_company or 
            normalized_company in doc_content or 
            normalized_company in doc_title):
            if query is None or query.lower() in doc_content or query.lower() in doc_title:
                results.append(doc)
    
    return results
