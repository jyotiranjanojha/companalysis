"""
Test file for Agentic RAG Pipeline.
Tests company validation, KB search, coverage grading, and routing.
"""

from company_validator import validate_company, get_company_info
from knowledge_base import search_knowledge_base
from coverage_grader import grade_coverage, get_coverage_summary
from web_searcher import web_search_fallback
from report_synthesizer import generate_template_report


def test_company_validator():
    """Tests company validation and info retrieval."""
    print("\n=== Testing Company Validator ===")
    
    # Test valid company
    result = get_company_info("Apple")
    assert result is not None, "Should find Apple"
    assert result["name"] == "Apple Inc.", f"Expected Apple Inc., got {result['name']}"
    assert result["sector"] == "Technology", f"Expected Technology, got {result['sector']}"
    print("  [OK] Valid company lookup works")
    
    # Test case insensitivity
    result = get_company_info("apple")
    assert result is not None, "Should find apple (lowercase)"
    print("  [OK] Case insensitive lookup works")
    
    # Test invalid company
    result = get_company_info("InvalidCompany")
    assert result is None, "Should return None for invalid company"
    print("  [OK] Invalid company returns None")
    
    print("Company Validator: All tests passed!")


def test_knowledge_base():
    """Tests knowledge base search functionality."""
    print("\n=== Testing Knowledge Base ===")
    
    # Test search for existing company
    docs = search_knowledge_base("Apple")
    assert len(docs) > 0, "Should find documents for Apple"
    assert docs[0]["company"] == "Apple", "Document should be for Apple"
    print(f"  [OK] Found {len(docs)} documents for Apple")
    
    # Test search for non-existing company
    docs = search_knowledge_base("NonExistentCompany")
    assert len(docs) == 0, "Should find no documents for non-existent company"
    print("  [OK] No documents for non-existent company")
    
    print("Knowledge Base: All tests passed!")


def test_coverage_grader():
    """Tests coverage grading logic."""
    print("\n=== Testing Coverage Grader ===")
    
    # Test with good documents
    docs = search_knowledge_base("Apple")
    assessment = grade_coverage(docs, "Apple")
    assert assessment["score"] > 0, "Score should be positive"
    assert "details" in assessment, "Should have details"
    print(f"  [OK] Coverage score: {assessment['score']}/100")
    print(f"  [OK] Sufficient: {assessment['is_sufficient']}")
    
    # Test with empty documents
    assessment = grade_coverage([], "Apple")
    assert assessment["score"] == 0, "Empty docs should score 0"
    print("  [OK] Empty documents score 0")
    
    print(f"\nCoverage Summary:\n{get_coverage_summary(assessment)}")
    print("Coverage Grader: All tests passed!")


def test_web_search_fallback():
    """Tests web search fallback module."""
    print("\n=== Testing Web Search Fallback ===")
    
    result = web_search_fallback("Apple", ["Microsoft", "Google"])
    assert "results" in result, "Should have results"
    assert len(result["results"]) > 0, "Should have at least one result"
    assert result["source"] == "live_web_search", "Source should be web search"
    print(f"  [OK] Web search returned {len(result['results'])} results")
    print("Web Search Fallback: All tests passed!")


def test_report_generation():
    """Tests report generation functionality."""
    print("\n=== Testing Report Generation ===")
    
    company_info = get_company_info("Apple")
    docs = search_knowledge_base("Apple")
    
    kb_content = "\n\n".join([
        f"Document: {doc['title']}\n{doc['content']}"
        for doc in docs
    ])
    
    report = generate_template_report(
        "Apple",
        company_info,
        kb_content,
        "internal_kb"
    )
    
    assert "Competitive Analysis Report" in report, "Should contain report title"
    assert "Apple" in report, "Should mention Apple"
    assert "Technology" in report, "Should mention sector"
    print("  [OK] Report generated successfully")
    print(f"  [OK] Report length: {len(report)} characters")
    print("Report Generation: All tests passed!")


def run_all_tests():
    """Runs all pipeline tests."""
    print("\n" + "="*60)
    print("Running Agentic RAG Pipeline Tests")
    print("="*60)
    
    test_company_validator()
    test_knowledge_base()
    test_coverage_grader()
    test_web_search_fallback()
    test_report_generation()
    
    print("\n" + "="*60)
    print("All Tests Completed Successfully!")
    print("="*60)


if __name__ == "__main__":
    run_all_tests()
