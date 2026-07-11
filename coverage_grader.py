"""
Deterministic coverage grading module.
Uses logic-based checks to evaluate retrieval quality.
"""

COVERAGE_THRESHOLDS = {
    "minimum_documents": 2,
    "minimum_content_length": 200,
    "required_sections": ["market", "competitors", "threats"],
    "minimum_keyword_matches": 3
}


def grade_coverage(documents, company_name):
    """
    Grades the coverage quality of retrieved documents using deterministic logic.
    
    Args:
        documents (list): Retrieved documents from KB
        company_name (str): Target company name
        
    Returns:
        dict: Coverage assessment with score and details
    """
    assessment = {
        "score": 0,
        "max_score": 100,
        "is_sufficient": False,
        "details": {}
    }
    
    if not documents:
        assessment["details"]["documents_found"] = 0
        assessment["details"]["reason"] = "No documents found"
        return assessment
    
    # Check 1: Number of documents (20 points)
    doc_count_score = min(len(documents) / COVERAGE_THRESHOLDS["minimum_documents"], 1.0) * 20
    assessment["details"]["documents_found"] = len(documents)
    assessment["details"]["doc_count_score"] = doc_count_score
    assessment["score"] += doc_count_score
    
    # Check 2: Content length (25 points)
    total_content_length = sum(len(doc.get("content", "")) for doc in documents)
    content_length_score = min(total_content_length / COVERAGE_THRESHOLDS["minimum_content_length"], 1.0) * 25
    assessment["details"]["total_content_length"] = total_content_length
    assessment["details"]["content_length_score"] = content_length_score
    assessment["score"] += content_length_score
    
    # Check 3: Company-specific content (25 points)
    company_mentions = sum(
        1 for doc in documents 
        if company_name.lower() in doc.get("content", "").lower()
    )
    company_score = min(company_mentions / len(documents), 1.0) * 25 if documents else 0
    assessment["details"]["company_mentions"] = company_mentions
    assessment["details"]["company_score"] = company_score
    assessment["score"] += company_score
    
    # Check 4: Required sections presence (30 points)
    combined_content = " ".join(doc.get("content", "") for doc in documents).lower()
    sections_found = sum(
        1 for section in COVERAGE_THRESHOLDS["required_sections"]
        if section in combined_content
    )
    sections_score = (sections_found / len(COVERAGE_THRESHOLDS["required_sections"])) * 30
    assessment["details"]["sections_found"] = sections_found
    assessment["details"]["sections_score"] = sections_score
    assessment["score"] += sections_score
    
    # Determine if coverage is sufficient (threshold: 60%)
    assessment["is_sufficient"] = assessment["score"] >= 60
    
    # Determine source quality
    if assessment["is_sufficient"]:
        assessment["details"]["source"] = "internal_kb"
        assessment["details"]["reason"] = "Sufficient coverage from internal knowledge base"
    else:
        assessment["details"]["source"] = "web_search_required"
        assessment["details"]["reason"] = "Insufficient coverage - web search fallback recommended"
    
    return assessment


def get_coverage_summary(assessment):
    """
    Returns a human-readable summary of the coverage assessment.
    
    Args:
        assessment (dict): Coverage assessment from grade_coverage
        
    Returns:
        str: Summary text
    """
    score = assessment["score"]
    max_score = assessment["max_score"]
    percentage = (score / max_score) * 100
    
    summary = f"Coverage Score: {score}/{max_score} ({percentage:.1f}%)\n"
    summary += f"Sufficient: {'Yes' if assessment['is_sufficient'] else 'No'}\n"
    summary += f"Source: {assessment['details'].get('source', 'unknown')}\n"
    summary += f"Reason: {assessment['details'].get('reason', 'N/A')}"
    
    return summary
