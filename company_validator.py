"""
Company validation and competitor identification module.
Validates company names and identifies sector and top competitors.
"""

# Known companies with their sectors and competitors
COMPANY_DATABASE = {
    "apple": {
        "name": "Apple Inc.",
        "sector": "Technology",
        "competitors": ["Microsoft", "Google", "Samsung", "Amazon"]
    },
    "microsoft": {
        "name": "Microsoft Corporation",
        "sector": "Technology",
        "competitors": ["Apple", "Google", "Amazon", "Oracle"]
    },
    "google": {
        "name": "Alphabet Inc. (Google)",
        "sector": "Technology",
        "competitors": ["Microsoft", "Apple", "Amazon", "Meta"]
    },
    "amazon": {
        "name": "Amazon.com Inc.",
        "sector": "E-commerce/Cloud",
        "competitors": ["Microsoft", "Google", "Walmart", "Shopify"]
    },
    "tesla": {
        "name": "Tesla Inc.",
        "sector": "Automotive/Energy",
        "competitors": ["BYD", "Ford", "General Motors", "Rivian"]
    },
    "nvidia": {
        "name": "NVIDIA Corporation",
        "sector": "Semiconductors",
        "competitors": ["AMD", "Intel", "Qualcomm", "Broadcom"]
    },
    "meta": {
        "name": "Meta Platforms Inc.",
        "sector": "Social Media/Tech",
        "competitors": ["Google", "Apple", "Snap", "TikTok"]
    },
    "netflix": {
        "name": "Netflix Inc.",
        "sector": "Entertainment/Streaming",
        "competitors": ["Disney+", "Amazon Prime", "HBO Max", "Hulu"]
    },
    "salesforce": {
        "name": "Salesforce Inc.",
        "sector": "Enterprise Software",
        "competitors": ["Microsoft", "Oracle", "SAP", "HubSpot"]
    },
    "intel": {
        "name": "Intel Corporation",
        "sector": "Semiconductors",
        "competitors": ["AMD", "NVIDIA", "TSMC", "Qualcomm"]
    }
}


def validate_company(company_name):
    """
    Validates if a company exists in our database.
    
    Args:
        company_name (str): Name of the company to validate
        
    Returns:
        dict: Company information if valid, None if not found
    """
    if not company_name:
        return None
    
    normalized_name = company_name.strip().lower()
    
    if normalized_name in COMPANY_DATABASE:
        return COMPANY_DATABASE[normalized_name]
    
    return None


def get_company_info(company_name):
    """
    Gets detailed company information including sector and competitors.
    
    Args:
        company_name (str): Name of the company
        
    Returns:
        dict: Company info with name, sector, and competitors
    """
    info = validate_company(company_name)
    if info:
        return {
            "name": info["name"],
            "sector": info["sector"],
            "competitors": info["competitors"]
        }
    return None
