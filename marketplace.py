#marketplace.py
"""
Marketplace connector module for e-commerce platform integration.
Provides templates and guidance for listing products on ONDC, Amazon, GeM, etc.
"""

import json
from typing import Dict, Any, List, Optional
from vectorstore import search_marketplace_templates
from groq_client import call_llm, call_llm_json


def find_suitable_marketplaces(
    user_profile_text: str,
    business_type: str,
    product_category: str
) -> Dict[str, Any]:
    """
    Find suitable e-commerce marketplaces based on business type.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_type: Type of business
        product_category: Product category
    
    Returns:
        Dictionary with marketplace recommendations
    """
    # Search marketplace templates
    query = f"{business_type} {product_category} marketplace"
    matched_templates = search_marketplace_templates(query, k=3)
    
    if not matched_templates:
        return {
            "error": "No marketplace templates found",
            "recommendation": "Ensure marketplace_templates.json is loaded"
        }
    
    # Get LLM analysis
    templates_context = "\n\n".join([
        f"Platform {i+1}: {t['platform']}\n"
        f"Category: {t['category']}\n"
        f"Template: {t['template_name']}\n"
        f"Description: {t['description']}"
        for i, t in enumerate(matched_templates)
    ])
    
    system_prompt = """You are an e-commerce consultant for rural businesses.
Recommend platforms based on product type, target market, and ease of use."""
    
    prompt = f"""Recommend marketplaces for this business:

PROFILE: {user_profile_text}
BUSINESS TYPE: {business_type}
PRODUCT CATEGORY: {product_category}

AVAILABLE PLATFORMS:
{templates_context}

Provide recommendations in JSON format:
{{
  "primary_platform": {{
    "name": "ONDC",
    "suitability_score": 0.9,
    "why_recommended": "Best for local food products with wide reach",
    "target_audience": "Urban consumers seeking quality rural products",
    "commission_rate": "0-5%",
    "onboarding_time": "2-3 weeks",
    "technical_difficulty": "Medium",
    "support_available": "Yes - via seller apps"
  }},
  "secondary_platforms": [
    {{
      "name": "WhatsApp Business",
      "suitability_score": 0.85,
      "why_recommended": "Direct customer relationships and zero commission",
      "best_for": "Building loyal customer base locally"
    }}
  ],
  "platform_comparison": [
    {{"platform": "ONDC", "pros": ["Wide reach", "Low cost"], "cons": ["Setup complexity"]}},
    {{"platform": "Amazon Karigar", "pros": ["Brand trust"], "cons": ["Higher commission"]}}
  ],
  "implementation_priority": [
    "Start with WhatsApp Business for immediate sales",
    "Parallelly work on ONDC registration",
    "Consider GeM if eligible for government contracts"
  ],
  "estimated_monthly_revenue": {{
    "conservative": 25000,
    "optimistic": 60000,
    "basis": "Based on similar businesses in category"
  }}
}}

Focus on platforms accessible to rural entrepreneurs with limited tech skills."""
    
    analysis = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    
    return {
        "matched_platforms": matched_templates,
        "recommendations": analysis
    }


def generate_product_listing(
    product_details: Dict[str, Any],
    platform: str = "ONDC"
) -> Dict[str, Any]:
    """
    Generate optimized product listing for specified platform.
    
    Args:
        product_details: Product information
        platform: Target platform name
    
    Returns:
        Dictionary with formatted listing
    """
    system_prompt = f"""You are an e-commerce copywriter specializing in rural products.
Create compelling, SEO-optimized listings for {platform}."""
    
    product_summary = json.dumps(product_details, indent=2)
    
    prompt = f"""Create product listing for {platform}:

PRODUCT DETAILS:
{product_summary}

Generate listing in JSON format:
{{
  "title": "SEO-optimized product title (max 200 chars)",
  "short_description": "Compelling 1-2 line description",
  "detailed_description": "Full product description with benefits, uses, and unique selling points",
  "key_features": ["Feature 1", "Feature 2", "Feature 3", "Feature 4", "Feature 5"],
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "pricing": {{
    "mrp": 350,
    "selling_price": 299,
    "discount_percent": 15,
    "unit": "500g bottle"
  }},
  "images_needed": ["Product front view", "Label close-up", "Usage/context shot", "Packaging"],
  "category_tags": ["Organic", "Handmade", "Chemical-free"],
  "target_keywords": "Keywords to rank for in search",
  "competitive_advantages": ["100% natural", "Direct from farmer", "No middlemen"],
  "customer_pain_points_addressed": ["Health conscious", "Supporting rural artisans"]
}}

Make listing persuasive for urban consumers buying rural products."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1000)
    return result


def create_onboarding_checklist(platform: str) -> Dict[str, Any]:
    """
    Create platform-specific onboarding checklist.
    
    Args:
        platform: Platform name
    
    Returns:
        Checklist with steps and requirements
    """
    checklists = {
        "ONDC": {
            "platform": "ONDC",
            "estimated_time": "2-3 weeks",
            "requirements": [
                {"item": "FSSAI license (for food products)", "status": "mandatory", "cost": 2000},
                {"item": "GST registration", "status": "mandatory", "cost": 0},
                {"item": "Bank account with UPI", "status": "mandatory", "cost": 0},
                {"item": "Product images (high quality)", "status": "mandatory", "cost": 5000},
                {"item": "Business PAN card", "status": "mandatory", "cost": 0}
            ],
            "steps": [
                {"step": 1, "action": "Choose ONDC seller app (Mystore, Pincode, etc.)", "duration": "1 day"},
                {"step": 2, "action": "Download app and start registration", "duration": "1 hour"},
                {"step": 3, "action": "Upload business documents (GST, PAN, bank)", "duration": "2 hours"},
                {"step": 4, "action": "Wait for verification", "duration": "3-5 days"},
                {"step": 5, "action": "Create product catalog with images", "duration": "2-3 days"},
                {"step": 6, "action": "Set pricing and inventory", "duration": "1 day"},
                {"step": 7, "action": "Go live and start selling", "duration": "1 day"}
            ],
            "support_contacts": ["ONDC helpline: 1800-XXX-XXXX", "Seller app support within app"],
            "tips": [
                "Start with 5-10 products, expand gradually",
                "Use clear, well-lit product photos",
                "Keep inventory updated to avoid cancellations"
            ]
        },
        "Amazon Karigar": {
            "platform": "Amazon Karigar",
            "estimated_time": "3-4 weeks",
            "requirements": [
                {"item": "Artisan certification or affidavit", "status": "mandatory", "cost": 500},
                {"item": "GST registration", "status": "optional", "cost": 0},
                {"item": "Bank account", "status": "mandatory", "cost": 0},
                {"item": "Product samples", "status": "recommended", "cost": 2000}
            ],
            "steps": [
                {"step": 1, "action": "Apply through Amazon Karigar program page", "duration": "1 hour"},
                {"step": 2, "action": "Submit artisan documentation", "duration": "1 day"},
                {"step": 3, "action": "Wait for approval", "duration": "7-10 days"},
                {"step": 4, "action": "Attend online training session", "duration": "2 hours"},
                {"step": 5, "action": "Create product listings", "duration": "3-4 days"},
                {"step": 6, "action": "Send samples to Amazon (if requested)", "duration": "1 week"},
                {"step": 7, "action": "Go live after approval", "duration": "1 day"}
            ],
            "support_contacts": ["Amazon Seller Support", "Karigar program manager"],
            "tips": [
                "Highlight traditional craftsmanship in descriptions",
                "Professional product photography is crucial",
                "Maintain consistent product quality"
            ]
        },
        "WhatsApp Business": {
            "platform": "WhatsApp Business",
            "estimated_time": "1-2 days",
            "requirements": [
                {"item": "Smartphone with WhatsApp", "status": "mandatory", "cost": 0},
                {"item": "Business phone number", "status": "mandatory", "cost": 0},
                {"item": "Product photos", "status": "mandatory", "cost": 1000}
            ],
            "steps": [
                {"step": 1, "action": "Download WhatsApp Business app", "duration": "10 mins"},
                {"step": 2, "action": "Set up business profile", "duration": "30 mins"},
                {"step": 3, "action": "Create product catalog", "duration": "2 hours"},
                {"step": 4, "action": "Set up auto-reply messages", "duration": "30 mins"},
                {"step": 5, "action": "Share catalog link with customers", "duration": "Ongoing"},
                {"step": 6, "action": "Enable WhatsApp Pay for payments", "duration": "1 hour"}
            ],
            "support_contacts": ["WhatsApp Business Help Center"],
            "tips": [
                "Update catalog regularly",
                "Respond to queries within 1 hour",
                "Use broadcast lists for promotions"
            ]
        }
    }
    
    return checklists.get(platform, {
        "error": f"Checklist not available for {platform}",
        "available_platforms": list(checklists.keys())
    })


def estimate_marketplace_costs(
    platform: str,
    monthly_sales: float
) -> Dict[str, Any]:
    """
    Estimate costs for selling on marketplace.
    
    Args:
        platform: Platform name
        monthly_sales: Expected monthly sales in INR
    
    Returns:
        Cost breakdown
    """
    cost_structures = {
        "ONDC": {
            "commission_rate": 0.02,  # 2%
            "payment_gateway": 0.018,  # 1.8%
            "logistics": 0.05,  # 5% of order value
            "packaging": 20  # Fixed per order
        },
        "Amazon": {
            "commission_rate": 0.15,  # 15%
            "payment_gateway": 0.02,
            "logistics": 0.08,
            "packaging": 30
        },
        "Meesho": {
            "commission_rate": 0.05,  # 5%
            "payment_gateway": 0.018,
            "logistics": 0.06,
            "packaging": 25
        },
        "WhatsApp Business": {
            "commission_rate": 0,
            "payment_gateway": 0.02,  # UPI charges
            "logistics": 0.07,  # Self-managed
            "packaging": 15
        }
    }
    
    structure = cost_structures.get(platform, cost_structures["ONDC"])
    
    # Assume 30 orders per month
    avg_order_value = monthly_sales / 30 if monthly_sales > 0 else 500
    num_orders = monthly_sales / avg_order_value if avg_order_value > 0 else 30
    
    commission = monthly_sales * structure['commission_rate']
    payment_fees = monthly_sales * structure['payment_gateway']
    logistics_cost = monthly_sales * structure['logistics']
    packaging_cost = num_orders * structure['packaging']
    
    total_costs = commission + payment_fees + logistics_cost + packaging_cost
    net_earnings = monthly_sales - total_costs
    profit_margin = (net_earnings / monthly_sales * 100) if monthly_sales > 0 else 0
    
    return {
        "platform": platform,
        "monthly_sales": round(monthly_sales, 2),
        "cost_breakdown": {
            "commission": round(commission, 2),
            "payment_gateway": round(payment_fees, 2),
            "logistics": round(logistics_cost, 2),
            "packaging": round(packaging_cost, 2)
        },
        "total_costs": round(total_costs, 2),
        "net_earnings": round(net_earnings, 2),
        "profit_margin_percent": round(profit_margin, 2),
        "cost_per_order": round(total_costs / num_orders, 2) if num_orders > 0 else 0,
        "recommendation": f"Net margin: {profit_margin:.1f}%. {'Good for this platform' if profit_margin > 15 else 'Consider negotiating rates or increasing order value'}"
    }


if __name__ == "__main__":
    print("Testing Marketplace Connector Module...\n")
    
    # Test marketplace finding
    print("=" * 60)
    print("TEST 1: Find Suitable Marketplaces")
    print("=" * 60)
    markets = find_suitable_marketplaces(
        "Rural organic honey producer",
        "Food & Beverages",
        "Organic Products"
    )
    if markets.get('recommendations'):
        print(f"Primary platform: {markets['recommendations'].get('primary_platform', {}).get('name', 'N/A')}")
    
    # Test onboarding checklist
    print("\n" + "=" * 60)
    print("TEST 2: Onboarding Checklist")
    print("=" * 60)
    checklist = create_onboarding_checklist("ONDC")
    print(f"Platform: {checklist['platform']}")
    print(f"Estimated time: {checklist['estimated_time']}")
    print(f"Total steps: {len(checklist['steps'])}")
    
    # Test cost estimation
    print("\n" + "=" * 60)
    print("TEST 3: Cost Estimation")
    print("=" * 60)
    costs = estimate_marketplace_costs("ONDC", monthly_sales=50000)
    print(f"Monthly sales: ₹{costs['monthly_sales']:,.0f}")
    print(f"Net earnings: ₹{costs['net_earnings']:,.0f}")
    print(f"Profit margin: {costs['profit_margin_percent']}%")