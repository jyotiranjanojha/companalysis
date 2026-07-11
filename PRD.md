Business Context
Strategy teams at large enterprises spend significant time manually gathering and synthesizing competitive intelligence. Analysts must search across internal research repositories, industry reports, and live news sources -- reconciling information from multiple, heterogeneous sources before they can produce a single actionable brief.

The challenge is that internal knowledge bases (analyst reports, positioning memos, pricing sheets) often contain richer, more curated intelligence than live web results -- but they go stale. A well-designed agentic system should first try to answer from the internal KB, and only fall back to live web search when the KB does not have sufficient coverage. This runtime decision is the core of Agentic RAG.

Objective
Build an end-to-end Agentic RAG pipeline that:

Accepts a company name as input
Validates the company, identifies its sector and top competitors
Retrieves relevant strategy documents from an internal Competitive Intelligence knowledge base
Grades the retrieval quality using a deterministic, logic-based coverage check
Routes to the internal KB path if coverage is sufficient, or falls back to live web search if not
Synthesizes a structured Competitive Analysis Report and reports which data source was used