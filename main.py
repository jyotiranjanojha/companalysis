"""
Main Agentic RAG Pipeline - LangGraph Version
Uses LangGraph state machine for orchestration.
"""

from dotenv import load_dotenv
from pipeline import run_pipeline


def display_results(result):
    """Display pipeline results."""
    print("\n" + "="*60)
    print("PIPELINE RESULTS")
    print("="*60)
    
    print(f"\nCompany: {result.get('company_full_name', result.get('company_name'))}")
    print(f"Sector: {result.get('sector')}")
    print(f"Competitors: {', '.join(result.get('competitors', []))}")
    print(f"Source: {result.get('source_type')}")
    print(f"Coverage Score: {result.get('coverage_score', 0):.1f}/100")
    
    if result.get("errors"):
        print(f"\nErrors: {result['errors']}")
    
    if result.get("report"):
        print("\n" + "="*60)
        print("GENERATED REPORT")
        print("="*60)
        print(result["report"])
    
    # Display pipeline log
    print("\n" + "="*60)
    print("PIPELINE LOG")
    print("="*60)
    for entry in result.get("pipeline_log", []):
        print(entry)


def main():
    """Main entry point."""
    load_dotenv()
    
    print("\nEnter a company name to analyze (or 'quit' to exit):")
    
    company_name = input("\nCompany: ").strip()
    
    if company_name.lower() in ['quit', 'exit', 'q']:
        print("Goodbye!")
        return
    
    if not company_name:
        print("Please enter a valid company name.")
        return
    
    # Run the LangGraph pipeline
    result = run_pipeline(company_name)
    
    # Display results
    display_results(result)


if __name__ == "__main__":
    main()
