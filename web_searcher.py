"""
Web search fallback module.
Uses Tavily API for live web search when internal KB coverage is insufficient.
"""

import os

try:
    from tavily import TavilyClient
    TAVILY_AVAILABLE = True
except ImportError:
    TAVILY_AVAILABLE = False


def web_search_fallback(company_name, competitors=None):
    """
    Performs live web search using Tavily API for competitive intelligence.
    
    Args:
        company_name (str): Target company name
        competitors (list): List of competitor names
        
    Returns:
        dict: Web search results
    """
    competitors = competitors or []
    
    api_key = os.environ.get("TAVILY_API_KEY")
    
    if api_key and TAVILY_AVAILABLE:
        return tavily_search(company_name, competitors, api_key)
    else:
        return simulated_search(company_name, competitors)


def tavily_search(company_name, competitors, api_key):
    """
    Executes real web search using Tavily API.
    
    Args:
        company_name (str): Target company name
        competitors (list): List of competitor names
        api_key (str): Tavily API key
        
    Returns:
        dict: Search results from Tavily
    """
    client = TavilyClient(api_key=api_key)
    
    # Search for company competitive intelligence
    search_query = f"{company_name} competitive analysis market position {', '.join(competitors[:2])} 2026"
    
    response = client.search(
        query=search_query,
        search_depth="advanced",
        max_results=5,
        include_answer=True,
        topic="news"
    )
    
    # Format Tavily results into our standard format
    results = []
    
    # Add the AI answer if available
    if response.get("answer"):
        results.append({
            "title": f"{company_name} - AI Summary",
            "content": response["answer"],
            "source": "Tavily AI Summary",
            "date": "2026-07-11",
            "type": "ai_summary"
        })
    
    # Add individual search results
    for item in response.get("results", []):
        results.append({
            "title": item.get("title", "Untitled"),
            "content": item.get("content", ""),
            "source": item.get("url", "Unknown"),
            "date": item.get("published_date", "Unknown"),
            "type": "web_article"
        })
    
    return {
        "company": company_name,
        "results": results,
        "source": "tavily_api",
        "note": "Results from Tavily web search API"
    }


def simulated_search(company_name, competitors):
    """
    Returns simulated web search results (fallback when API not available).
    
    Args:
        company_name (str): Target company name
        competitors (list): List of competitor names
        
    Returns:
        dict: Simulated search results
    """
    competitors = competitors or []
    
    return {
        "company": company_name,
        "results": [
            {
                "title": f"{company_name} Latest News and Market Analysis",
                "content": f"""Recent developments for {company_name}:
- Stock performance and analyst ratings updated quarterly
- New product launches and strategic initiatives
- Market positioning relative to key competitors: {', '.join(competitors[:3])}
- Industry trends affecting the {company_name} sector""",
                "source": "Simulated - Financial News",
                "date": "2026-07-10",
                "type": "web_article"
            },
            {
                "title": f"Competitive Landscape: {company_name} vs {competitors[0] if competitors else 'Industry Peers'}",
                "content": f"""Comparative analysis of {company_name}:
- Revenue growth and profitability metrics
- Market share trends over past 4 quarters
- Strategic advantages and vulnerabilities
- Recent competitive moves and responses""",
                "source": "Simulated - Industry Analysis",
                "date": "2026-07-08",
                "type": "web_analysis"
            }
        ],
        "source": "simulated",
        "note": "Simulated results - Tavily API not configured"
    }


def format_web_results(web_results):
    """
    Formats web search results for report synthesis.
    
    Args:
        web_results (dict): Raw web search results
        
    Returns:
        str: Formatted content for report synthesis
    """
    formatted = f"Web Search Results for: {web_results['company']}\n"
    formatted += f"Source: {web_results.get('source', 'unknown')}\n\n"
    
    for result in web_results.get("results", []):
        formatted += f"---\n"
        formatted += f"Title: {result.get('title', 'No title')}\n"
        formatted += f"Source: {result.get('source', 'Unknown')}\n"
        formatted += f"Date: {result.get('date', 'Unknown')}\n"
        formatted += f"Content: {result.get('content', 'No content')}\n\n"
    
    return formatted
