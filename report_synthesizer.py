"""
Report synthesis module.
Generates structured Competitive Analysis Reports using LLM.
Supports Ollama (local) and OpenAI APIs.
"""

import os

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


# Default Ollama model
DEFAULT_OLLAMA_MODEL = "llama3.2"


def create_report_prompt(company_name, company_info, kb_content, source_type):
    """
    Creates the prompt for report generation.
    
    Args:
        company_name (str): Target company name
        company_info (dict): Company sector and competitors
        kb_content (str): Retrieved content from KB or web
        source_type (str): "internal_kb" or "web_search"
        
    Returns:
        str: Formatted prompt for LLM
    """
    prompt = f"""You are a senior strategy analyst. Generate a structured Competitive Analysis Report for {company_name}.

Company Information:
- Name: {company_info['name']}
- Sector: {company_info['sector']}
- Key Competitors: {', '.join(company_info['competitors'])}

Data Source: {source_type}

Retrieved Intelligence:
{kb_content}

Generate a report with the following structure:

# Competitive Analysis Report: {company_name}

## Executive Summary
[2-3 sentence overview of competitive position]

## Company Overview
- Sector: {company_info['sector']}
- Market Position: [Based on retrieved data]
- Key Metrics: [Financial/market metrics if available]

## Competitive Landscape
### Direct Competitors
[Analysis of each major competitor mentioned in data]

### Competitive Advantages
[Strengths relative to competitors]

### Competitive Vulnerabilities
[Weaknesses or threats identified]

## Market Dynamics
- Industry Trends: [Relevant sector trends]
- Growth Drivers: [Factors driving growth]
- Key Threats: [Challenges facing the company]

## Strategic Implications
[Key takeaways and recommendations]

## Data Source Attribution
This report was generated using: {source_type}
- {"Internal Knowledge Base documents" if source_type == "internal_kb" else "Live web search results"}
- Confidence Level: {"High" if source_type == "internal_kb" else "Medium"} (based on data source)

---
Report Generated: [Current Date]
Analyst: Agentic RAG System
"""
    return prompt


def synthesize_report(company_name, company_info, content, source_type):
    """
    Synthesizes a competitive analysis report using LLM.
    
    Args:
        company_name (str): Target company name
        company_info (dict): Company info with sector and competitors
        content (str): Retrieved content (KB or web search results)
        source_type (str): "internal_kb" or "web_search"
        
    Returns:
        str: Generated report
    """
    # Try Ollama first (local LLM)
    if OLLAMA_AVAILABLE:
        try:
            return ollama_synthesize(company_name, company_info, content, source_type)
        except Exception as e:
            print(f"  [!] Ollama failed: {e}")
    
    # Try OpenAI if configured
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key and OPENAI_AVAILABLE:
        try:
            return openai_synthesize(company_name, company_info, content, source_type, api_key)
        except Exception as e:
            print(f"  [!] OpenAI failed: {e}")
    
    # Fallback to template
    return generate_template_report(company_name, company_info, content, source_type)


def ollama_synthesize(company_name, company_info, content, source_type):
    """
    Generates report using Ollama local LLM.
    
    Args:
        company_name (str): Target company name
        company_info (dict): Company info
        content (str): Retrieved content
        source_type (str): Data source type
        
    Returns:
        str: Generated report
    """
    prompt = create_report_prompt(company_name, company_info, content, source_type)
    model = os.environ.get("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    
    response = ollama.generate(
        model=model,
        prompt=prompt,
        options={
            "temperature": 0.7,
            "num_predict": 2000
        }
    )
    
    return response["response"]


def openai_synthesize(company_name, company_info, content, source_type, api_key):
    """
    Generates report using OpenAI API.
    
    Args:
        company_name (str): Target company name
        company_info (dict): Company info
        content (str): Retrieved content
        source_type (str): Data source type
        api_key (str): OpenAI API key
        
    Returns:
        str: Generated report
    """
    client = OpenAI(api_key=api_key)
    prompt = create_report_prompt(company_name, company_info, content, source_type)
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a senior strategy analyst specializing in competitive intelligence and market analysis."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=2000
    )
    
    return response.choices[0].message.content


def generate_template_report(company_name, company_info, content, source_type):
    """
    Generates a template-based report when LLM APIs are not available.
    
    Args:
        company_name (str): Target company name
        company_info (dict): Company info
        content (str): Retrieved content
        source_type (str): Data source type
        
    Returns:
        str: Template-generated report
    """
    report = f"""# Competitive Analysis Report: {company_info['name']}

## Executive Summary
{company_info['name']} operates in the {company_info['sector']} sector and competes with {', '.join(company_info['competitors'][:3])}. This report provides a competitive analysis based on {source_type.replace('_', ' ')} data.

## Company Overview
- **Name:** {company_info['name']}
- **Sector:** {company_info['sector']}
- **Key Competitors:** {', '.join(company_info['competitors'])}

## Competitive Landscape

### Direct Competitors
"""
    
    for i, competitor in enumerate(company_info['competitors'], 1):
        report += f"{i}. **{competitor}** - Major competitor in {company_info['sector']}\n"
    
    report += f"""
### Competitive Advantages
- Strong brand recognition in {company_info['sector']}
- Established market position
- Diversified product/service portfolio

### Competitive Vulnerabilities
- Market share pressure from competitors
- Need for continuous innovation
- Regulatory and market risks

## Market Dynamics
- **Industry Trends:** Digital transformation and AI adoption continue to reshape {company_info['sector']}
- **Growth Drivers:** Innovation, market expansion, and strategic partnerships
- **Key Threats:** Competitive intensity and rapid technological change

## Strategic Implications
1. Maintain focus on core competitive advantages
2. Monitor competitor movements closely
3. Invest in innovation and market expansion

## Data Source Attribution
This report was generated using: **{source_type.replace('_', ' ').title()}**
- Confidence Level: {'High' if source_type == 'internal_kb' else 'Medium'}

---
**Report Generated:** July 2026
**Analyst:** Agentic RAG Pipeline

### Retrieved Intelligence Summary:
{content[:500]}{'...' if len(content) > 500 else ''}
"""
    
    return report
