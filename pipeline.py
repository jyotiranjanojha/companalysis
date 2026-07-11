"""
LangGraph State Machine for Agentic RAG Pipeline.
Implements 6 stages: validate_company -> identify_sector -> identify_competitors ->
retrieve_from_kb -> grade_retrieval -> [gather_strategy_data | generate_report]
"""

import os
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from tavily import TavilyClient
import ollama


# ============================================================
# State Definition
# ============================================================

class PipelineState(TypedDict):
    """State for the Agentic RAG pipeline."""
    # Input
    company_name: str
    
    # Stage 1: validate_company
    is_valid_company: bool
    company_full_name: Optional[str]
    
    # Stage 2: identify_sector
    sector: Optional[str]
    sector_confidence: float
    
    # Stage 3: identify_competitors
    competitors: List[str]
    competitor_details: Dict[str, Any]
    
    # Stage 4: retrieve_from_kb
    kb_documents: List[Dict[str, Any]]
    kb_content: str
    
    # Stage 5: grade_retrieval
    coverage_score: float
    coverage_sufficient: bool
    source_type: str  # "internal_kb" or "web_search"
    
    # Stage 6a: gather_strategy_data (fallback)
    web_results: List[Dict[str, Any]]
    web_content: str
    
    # Stage 6b: generate_report
    report: Optional[str]
    
    # Metadata
    errors: List[str]
    pipeline_log: List[str]


# ============================================================
# Helper Functions
# ============================================================

def get_tavily_client():
    """Get Tavily client if API key is available."""
    api_key = os.environ.get("TAVILY_API_KEY")
    if api_key:
        return TavilyClient(api_key=api_key)
    return None


def llm_generate(prompt: str) -> str:
    """Generate text using Ollama LLM."""
    try:
        response = ollama.generate(
            model="llama3.2",
            prompt=prompt,
            options={"temperature": 0.3, "num_predict": 500}
        )
        return response["response"]
    except Exception as e:
        return f"LLM error: {str(e)}"


def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Search the web using Tavily API."""
    client = get_tavily_client()
    if not client:
        return []
    
    try:
        response = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results
        )
        return response.get("results", [])
    except Exception as e:
        print(f"  [!] Web search error: {e}")
        return []


# ============================================================
# Stage 1: validate_company
# ============================================================

def validate_company(state: PipelineState) -> PipelineState:
    """
    Stage 1: Validate company using web heuristics + LLM gate.
    Confirms the company exists and is a legitimate business entity.
    """
    company_name = state["company_name"]
    log = state.get("pipeline_log", [])
    errors = state.get("errors", [])
    
    log.append(f"[Stage 1] Validating company: {company_name}")
    print(f"\n[Stage 1] Validating company: {company_name}")
    
    # Web heuristics: Search for company information
    search_results = web_search(f"{company_name} company official website investor relations")
    
    # LLM gate: Use LLM to validate if this is a real company
    validation_prompt = f"""Is "{company_name}" a legitimate, well-known company or business entity?
    
Based on these search results:
{[r.get('title', '') + ' - ' + r.get('content', '')[:100] for r in search_results[:3]]}

Answer with ONLY:
- VALID if it's a real company
- INVALID if it's not a recognized company
- UNCERTAIN if unclear

Answer:"""
    
    llm_response = llm_generate(validation_prompt).strip().upper()
    
    # Determine validation result
    is_valid = "VALID" in llm_response or len(search_results) >= 2
    company_full_name = company_name
    
    # Try to extract full company name from search results
    if search_results:
        first_result = search_results[0].get("title", "")
        if company_name.lower() in first_result.lower():
            company_full_name = first_result.split("-")[0].strip() if "-" in first_result else first_result
    
    state["is_valid_company"] = is_valid
    state["company_full_name"] = company_full_name
    
    if is_valid:
        log.append(f"  [OK] Company validated: {company_full_name}")
        print(f"  [OK] Company validated: {company_full_name}")
    else:
        log.append(f"  [X] Company validation failed for: {company_name}")
        print(f"  [X] Company validation failed for: {company_name}")
        errors.append(f"Company '{company_name}' could not be validated")
    
    state["pipeline_log"] = log
    state["errors"] = errors
    
    return state


def route_after_validation(state: PipelineState) -> str:
    """Route based on company validation result."""
    if state.get("is_valid_company"):
        return "identify_sector"
    return END


# ============================================================
# Stage 2: identify_sector
# ============================================================

def identify_sector(state: PipelineState) -> PipelineState:
    """
    Stage 2: Identify sector using multi-strategy web search + pattern matching.
    """
    company_name = state["company_name"]
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 2] Identifying sector for: {company_name}")
    print(f"\n[Stage 2] Identifying sector for: {company_name}")
    
    # Multi-strategy web search
    searches = [
        f"{company_name} industry sector market",
        f"{company_name} what industry does operate in",
        f"{company_name} competitors market sector"
    ]
    
    all_results = []
    for query in searches:
        results = web_search(query, max_results=3)
        all_results.extend(results)
    
    # Pattern matching: Extract sector from search results
    combined_text = " ".join([r.get("content", "") for r in all_results])
    
    # Common sector patterns
    sector_patterns = {
        "Technology": ["technology", "tech", "software", "cloud", "ai", "artificial intelligence", "semiconductor"],
        "E-commerce": ["e-commerce", "ecommerce", "retail", "online shopping", "marketplace"],
        "Healthcare": ["healthcare", "health", "medical", "pharmaceutical", "biotech"],
        "Finance": ["finance", "banking", "fintech", "insurance", "financial services"],
        "Automotive": ["automotive", "car", "vehicle", "ev", "electric vehicle"],
        "Entertainment": ["entertainment", "streaming", "media", "gaming", "content"],
        "Energy": ["energy", "oil", "gas", "renewable", "solar", "wind"],
        "Telecommunications": ["telecom", "telecommunications", "wireless", "carrier"],
        "Consumer Goods": ["consumer", "cpg", "food", "beverage", "retail"],
    }
    
    detected_sector = "Unknown"
    best_score = 0
    
    combined_lower = combined_text.lower()
    for sector, keywords in sector_patterns.items():
        score = sum(1 for kw in keywords if kw in combined_lower)
        if score > best_score:
            best_score = score
            detected_sector = sector
    
    # LLM refinement
    if all_results:
        refinement_prompt = f"""Based on these search results about {company_name}:
        
{[r.get('title', '') + ': ' + r.get('content', '')[:150] for r in all_results[:3]]}

What is the PRIMARY industry sector this company operates in?
Answer with ONLY the sector name (e.g., Technology, Healthcare, Finance):"""
        
        llm_sector = llm_generate(refinement_prompt).strip()
        if llm_sector and len(llm_sector) < 50:
            detected_sector = llm_sector
    
    state["sector"] = detected_sector
    state["sector_confidence"] = min(best_score / 3, 1.0) if best_score > 0 else 0.5
    
    log.append(f"  [OK] Sector identified: {detected_sector}")
    print(f"  [OK] Sector identified: {detected_sector}")
    
    state["pipeline_log"] = log
    return state


# ============================================================
# Stage 3: identify_competitors
# ============================================================

def identify_competitors(state: PipelineState) -> PipelineState:
    """
    Stage 3: Identify competitors via web search + ranked extraction.
    """
    company_name = state["company_name"]
    sector = state.get("sector", "Unknown")
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 3] Identifying competitors for: {company_name}")
    print(f"\n[Stage 3] Identifying competitors for: {company_name}")
    
    # Web search for competitors
    searches = [
        f"{company_name} top competitors {sector}",
        f"{company_name} competitive landscape market rivals",
        f"companies competing with {company_name}"
    ]
    
    all_results = []
    for query in searches:
        results = web_search(query, max_results=3)
        all_results.extend(results)
    
    # Extract competitor names using LLM
    competitors = []
    if all_results:
        extraction_prompt = f"""Based on these search results about {company_name} in the {sector} sector:

{[r.get('title', '') + ': ' + r.get('content', '')[:200] for r in all_results[:5]]}

List the TOP 5 main competitors of {company_name}.
Return ONLY a comma-separated list of competitor company names (no explanations).
Example: Company A, Company B, Company C, Company D, Company E"""
        
        llm_response = llm_generate(extraction_prompt)
        
        # Parse competitors from LLM response
        if llm_response:
            # Clean up the response and split by comma
            cleaned = llm_response.strip().replace("\n", ",")
            competitors = [c.strip() for c in cleaned.split(",") if c.strip()]
            competitors = competitors[:5]  # Limit to top 5
    
    state["competitors"] = competitors
    state["competitor_details"] = {
        "search_results_count": len(all_results),
        "method": "web_search + llm_extraction"
    }
    
    log.append(f"  [OK] Competitors identified: {', '.join(competitors)}")
    print(f"  [OK] Competitors identified: {', '.join(competitors)}")
    
    state["pipeline_log"] = log
    return state


# ============================================================
# Stage 4: retrieve_from_kb
# ============================================================

def retrieve_from_kb(state: PipelineState) -> PipelineState:
    """
    Stage 4: Semantic search over internal ChromaDB knowledge base.
    """
    company_name = state["company_name"]
    sector = state.get("sector", "")
    competitors = state.get("competitors", [])
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 4] Retrieving from internal knowledge base")
    print(f"\n[Stage 4] Retrieving from internal knowledge base")
    
    # Import ChromaDB
    try:
        import chromadb
        from chromadb.config import Settings
        
        # Initialize ChromaDB client (persistent)
        db_path = os.path.join(os.path.dirname(__file__), "chroma_db")
        client = chromadb.PersistentClient(path=db_path)
        
        # Get or create collection
        collection = client.get_or_create_collection(
            name="competitive_intelligence",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Check if collection is empty, if so, populate it
        if collection.count() == 0:
            log.append("  [*] Populating ChromaDB with documents...")
            print("  [*] Populating ChromaDB with documents...")
            _populate_chromadb(collection)
        
        # Build query
        query_text = f"{company_name} {sector} competitive analysis"
        
        # Semantic search
        results = collection.query(
            query_texts=[query_text],
            n_results=5
        )
        
        # Process results
        kb_documents = []
        kb_content_parts = []
        
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 1.0
                
                doc_entry = {
                    "id": results["ids"][0][i] if results["ids"] else f"doc_{i}",
                    "content": doc,
                    "metadata": metadata,
                    "relevance_score": 1 - distance  # Convert distance to similarity
                }
                kb_documents.append(doc_entry)
                kb_content_parts.append(f"Document {i+1}:\n{doc[:500]}")
        
        kb_content = "\n\n".join(kb_content_parts)
        
    except ImportError:
        log.append("  [!] ChromaDB not available, using fallback search")
        print("  [!] ChromaDB not available, using fallback search")
        kb_documents, kb_content = _fallback_kb_search(company_name)
    except Exception as e:
        log.append(f"  [!] ChromaDB error: {e}, using fallback")
        print(f"  [!] ChromaDB error: {e}, using fallback")
        kb_documents, kb_content = _fallback_kb_search(company_name)
    
    state["kb_documents"] = kb_documents
    state["kb_content"] = kb_content
    
    log.append(f"  [OK] Found {len(kb_documents)} documents in KB")
    print(f"  [OK] Found {len(kb_documents)} documents in KB")
    
    state["pipeline_log"] = log
    return state


def _populate_chromadb(collection):
    """Populate ChromaDB with initial documents."""
    from PyPDF2 import PdfReader
    from pathlib import Path
    
    # Load built-in documents
    from knowledge_base import KNOWLEDGE_BASE
    
    documents = []
    ids = []
    metadatas = []
    
    for doc in KNOWLEDGE_BASE:
        documents.append(doc["content"])
        ids.append(doc["id"])
        metadatas.append({
            "title": doc["title"],
            "company": doc["company"],
            "source": doc["source"],
            "type": doc["type"]
        })
    
    # Load PDFs
    pdf_dir = Path(__file__).parent / "corpus_pdfs"
    if pdf_dir.exists():
        for pdf_file in pdf_dir.glob("*.pdf"):
            try:
                reader = PdfReader(pdf_file)
                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                if text.strip():
                    documents.append(text[:1000])  # Limit for ChromaDB
                    ids.append(f"pdf_{pdf_file.stem}")
                    metadatas.append({
                        "title": pdf_file.stem.replace("_", " ").title(),
                        "company": pdf_file.stem.split("_")[0].title(),
                        "source": f"PDF: {pdf_file.name}",
                        "type": "pdf_document"
                    })
            except Exception as e:
                print(f"    [!] Error loading {pdf_file.name}: {e}")
    
    # Add to ChromaDB in batches
    batch_size = 100
    for i in range(0, len(documents), batch_size):
        batch_docs = documents[i:i+batch_size]
        batch_ids = ids[i:i+batch_size]
        batch_meta = metadatas[i:i+batch_size]
        
        collection.add(
            documents=batch_docs,
            ids=batch_ids,
            metadatas=batch_meta
        )
    
    print(f"    Populated ChromaDB with {len(documents)} documents")


def _fallback_kb_search(company_name: str):
    """Fallback KB search using simple string matching."""
    from knowledge_base import search_knowledge_base
    
    docs = search_knowledge_base(company_name)
    kb_content = "\n\n".join([
        f"Document: {doc['title']}\n{doc['content']}"
        for doc in docs
    ])
    
    return docs, kb_content


# ============================================================
# Stage 5: grade_retrieval
# ============================================================

def grade_retrieval(state: PipelineState) -> PipelineState:
    """
    Stage 5: Deterministic coverage check.
    SUFFICIENT -> KB path, INSUFFICIENT -> web fallback
    """
    kb_documents = state.get("kb_documents", [])
    company_name = state["company_name"]
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 5] Grading retrieval coverage")
    print(f"\n[Stage 5] Grading retrieval coverage")
    
    # Deterministic coverage check
    score = 0
    max_score = 100
    
    # Check 1: Number of documents (25 points)
    doc_count_score = min(len(kb_documents) / 2, 1.0) * 25
    score += doc_count_score
    
    # Check 2: Content relevance (25 points)
    company_mentions = sum(
        1 for doc in kb_documents
        if company_name.lower() in doc.get("content", "").lower()
    )
    relevance_score = min(company_mentions / max(len(kb_documents), 1), 1.0) * 25
    score += relevance_score
    
    # Check 3: Total content length (25 points)
    total_length = sum(len(doc.get("content", "")) for doc in kb_documents)
    length_score = min(total_length / 500, 1.0) * 25
    score += length_score
    
    # Check 4: Data source quality (25 points)
    has_metadata = sum(1 for doc in kb_documents if doc.get("metadata"))
    metadata_score = min(has_metadata / max(len(kb_documents), 1), 1.0) * 25
    score += metadata_score
    
    # Determine if sufficient (threshold: 50%)
    sufficient = score >= 50
    source_type = "internal_kb" if sufficient else "web_search"
    
    state["coverage_score"] = score
    state["coverage_sufficient"] = sufficient
    state["source_type"] = source_type
    
    status = "SUFFICIENT" if sufficient else "INSUFFICIENT"
    log.append(f"  Coverage Score: {score:.1f}/100 - {status}")
    print(f"  Coverage Score: {score:.1f}/100 - {status}")
    print(f"  Source: {source_type}")
    
    state["pipeline_log"] = log
    return state


def route_after_grading(state: PipelineState) -> str:
    """Route based on coverage grading."""
    if state.get("coverage_sufficient"):
        return "generate_report"
    return "gather_strategy_data"


# ============================================================
# Stage 6a: gather_strategy_data (fallback)
# ============================================================

def gather_strategy_data(state: PipelineState) -> PipelineState:
    """
    Stage 6a: Fallback only - live Tavily web search for each entity.
    """
    company_name = state["company_name"]
    competitors = state.get("competitors", [])
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 6a] Gathering strategy data via web search (fallback)")
    print(f"\n[Stage 6a] Gathering strategy data via web search (fallback)")
    
    web_results = []
    web_content_parts = []
    
    # Search for company data
    entities = [company_name] + competitors[:3]
    
    for entity in entities:
        query = f"{entity} competitive strategy market position 2024 2025"
        results = web_search(query, max_results=2)
        
        for result in results:
            web_results.append({
                "entity": entity,
                "title": result.get("title", ""),
                "content": result.get("content", ""),
                "source": result.get("url", "web")
            })
            web_content_parts.append(
                f"Entity: {entity}\n"
                f"Title: {result.get('title', '')}\n"
                f"Content: {result.get('content', '')}\n"
            )
    
    state["web_results"] = web_results
    state["web_content"] = "\n\n---\n\n".join(web_content_parts)
    
    log.append(f"  [OK] Gathered {len(web_results)} web results")
    print(f"  [OK] Gathered {len(web_results)} web results")
    
    state["pipeline_log"] = log
    return state


# ============================================================
# Stage 6b: generate_report
# ============================================================

def generate_report(state: PipelineState) -> PipelineState:
    """
    Stage 6b: LLM synthesis of the Competitor Comparison Report.
    """
    company_name = state["company_name"]
    company_full_name = state.get("company_full_name", company_name)
    sector = state.get("sector", "Unknown")
    competitors = state.get("competitors", [])
    source_type = state.get("source_type", "internal_kb")
    log = state.get("pipeline_log", [])
    
    log.append(f"[Stage 6b] Generating competitive analysis report")
    print(f"\n[Stage 6b] Generating competitive analysis report")
    
    # Get content based on source type
    if source_type == "internal_kb":
        content = state.get("kb_content", "")
    else:
        content = state.get("web_content", "")
    
    # Build prompt for LLM
    prompt = f"""You are a senior strategy analyst. Generate a detailed Competitive Analysis Report.

Company: {company_full_name}
Sector: {sector}
Competitors: {', '.join(competitors)}
Data Source: {source_type}

Retrieved Intelligence:
{content[:2000]}

Generate a comprehensive report with:
1. Executive Summary (2-3 sentences)
2. Company Overview (sector, market position, key metrics)
3. Competitive Landscape (analyze each competitor)
4. Competitive Advantages & Vulnerabilities
5. Market Dynamics (trends, growth drivers, threats)
6. Strategic Implications (3-5 recommendations)
7. Data Source Attribution

Format as clean markdown. Be specific and data-driven."""
    
    # Generate with Ollama
    try:
        response = ollama.generate(
            model="llama3.2",
            prompt=prompt,
            options={"temperature": 0.7, "num_predict": 2000}
        )
        report = response["response"]
    except Exception as e:
        log.append(f"  [!] LLM generation failed: {e}")
        print(f"  [!] LLM generation failed: {e}")
        report = _generate_fallback_report(state)
    
    state["report"] = report
    
    log.append(f"  [OK] Report generated ({len(report)} chars)")
    print(f"  [OK] Report generated ({len(report)} chars)")
    
    state["pipeline_log"] = log
    return state


def _generate_fallback_report(state: PipelineState) -> str:
    """Generate fallback report without LLM."""
    company_name = state["company_name"]
    sector = state.get("sector", "Unknown")
    competitors = state.get("competitors", [])
    source_type = state.get("source_type", "internal_kb")
    
    return f"""# Competitive Analysis Report: {company_name}

## Executive Summary
This report provides a competitive analysis of {company_name} in the {sector} sector.

## Company Overview
- **Company:** {company_name}
- **Sector:** {sector}
- **Key Competitors:** {', '.join(competitors)}

## Data Source
Analysis based on: {source_type}

## Retrieved Intelligence
{state.get('kb_content', state.get('web_content', 'No data available'))[:1000]}

---
*Generated by Agentic RAG Pipeline*
"""


# ============================================================
# Build the Graph
# ============================================================

def build_pipeline():
    """Build the LangGraph state machine."""
    workflow = StateGraph(PipelineState)
    
    # Add nodes
    workflow.add_node("validate_company", validate_company)
    workflow.add_node("identify_sector", identify_sector)
    workflow.add_node("identify_competitors", identify_competitors)
    workflow.add_node("retrieve_from_kb", retrieve_from_kb)
    workflow.add_node("grade_retrieval", grade_retrieval)
    workflow.add_node("gather_strategy_data", gather_strategy_data)
    workflow.add_node("generate_report", generate_report)
    
    # Set entry point
    workflow.set_entry_point("validate_company")
    
    # Add edges
    workflow.add_conditional_edges(
        "validate_company",
        route_after_validation,
        {
            "identify_sector": "identify_sector",
            END: END
        }
    )
    
    workflow.add_edge("identify_sector", "identify_competitors")
    workflow.add_edge("identify_competitors", "retrieve_from_kb")
    workflow.add_edge("retrieve_from_kb", "grade_retrieval")
    
    workflow.add_conditional_edges(
        "grade_retrieval",
        route_after_grading,
        {
            "gather_strategy_data": "gather_strategy_data",
            "generate_report": "generate_report"
        }
    )
    
    workflow.add_edge("gather_strategy_data", "generate_report")
    workflow.add_edge("generate_report", END)
    
    return workflow.compile()


# ============================================================
# Main Execution
# ============================================================

def run_pipeline(company_name: str) -> PipelineState:
    """
    Run the complete Agentic RAG pipeline.
    
    Args:
        company_name: Name of the company to analyze
        
    Returns:
        Final pipeline state with report
    """
    from dotenv import load_dotenv
    load_dotenv()
    
    print(f"\n{'='*60}")
    print(f"LangGraph Agentic RAG Pipeline")
    print(f"{'='*60}")
    
    # Initialize state
    initial_state: PipelineState = {
        "company_name": company_name,
        "is_valid_company": False,
        "company_full_name": None,
        "sector": None,
        "sector_confidence": 0.0,
        "competitors": [],
        "competitor_details": {},
        "kb_documents": [],
        "kb_content": "",
        "coverage_score": 0.0,
        "coverage_sufficient": False,
        "source_type": "",
        "web_results": [],
        "web_content": "",
        "report": None,
        "errors": [],
        "pipeline_log": []
    }
    
    # Build and run the graph
    app = build_pipeline()
    final_state = app.invoke(initial_state)
    
    print(f"\n{'='*60}")
    print(f"Pipeline Complete!")
    print(f"{'='*60}")
    
    return final_state


if __name__ == "__main__":
    # Test the pipeline
    result = run_pipeline("Apple")
    
    if result.get("report"):
        print("\n" + "="*60)
        print("GENERATED REPORT")
        print("="*60)
        print(result["report"])
