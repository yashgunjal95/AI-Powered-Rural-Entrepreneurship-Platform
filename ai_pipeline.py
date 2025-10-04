#ai_pipline.py
"""
AI Pipeline orchestrator using LangChain for RAG and business logic.
Provides high-level functions for business plan generation, marketing content, and finance matching.
"""

import json
from typing import Dict, Any, List, Optional
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_core.output_parsers import BaseOutputParser

from groq_client import call_llm, call_llm_json
from vectorstore import search_schemes


class JSONOutputParser(BaseOutputParser):
    """Custom parser to extract JSON from LLM output."""
    
    def parse(self, text: str) -> Dict[str, Any]:
        """Parse JSON from text, handling markdown code blocks."""
        try:
            # Remove markdown code blocks if present
            if "```json" in text:
                start = text.find("```json") + 7
                end = text.find("```", start)
                text = text[start:end].strip()
            elif "```" in text:
                start = text.find("```") + 3
                end = text.find("```", start)
                text = text[start:end].strip()
            
            return json.loads(text)
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON", "raw_text": text}


def generate_business_plan(user_profile_text: str) -> Dict[str, Any]:
    """
    Generate a structured business plan based on user profile.
    
    Args:
        user_profile_text: Description of user's background, skills, budget, location
    
    Returns:
        Dictionary with business plan structure
    """
    system_prompt = """You are an expert business advisor for rural entrepreneurs in India. 
Create practical, actionable business plans tailored to rural markets and local resources."""
    
    prompt = f"""Based on this entrepreneur profile, create a detailed business plan in JSON format:

Profile: {user_profile_text}

Return a JSON object with this structure:
{{
  "business_name": "proposed business name",
  "business_type": "category (e.g., agriculture, handicraft, retail)",
  "executive_summary": "2-3 sentence overview",
  "target_market": "description of target customers",
  "products_services": ["list", "of", "offerings"],
  "startup_costs": {{
    "equipment": 50000,
    "inventory": 30000,
    "licenses": 10000,
    "working_capital": 20000,
    "total": 110000
  }},
  "revenue_model": "how business will make money",
  "monthly_projections": {{
    "revenue": 50000,
    "expenses": 30000,
    "profit": 20000
  }},
  "implementation_steps": ["step 1", "step 2", "step 3"],
  "key_resources_needed": ["resource 1", "resource 2"],
  "potential_challenges": ["challenge 1", "challenge 2"]
}}

Ensure all numbers are realistic for rural Indian markets and in INR."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1500)
    return result


def generate_marketing_content(
    user_profile_text: str, 
    language_code: str = "en"
) -> Dict[str, str]:
    """
    Generate marketing content (flyer and WhatsApp message) for the business.
    
    Args:
        user_profile_text: Business and entrepreneur description
        language_code: Target language (en, hi, ta, etc.)
    
    Returns:
        Dictionary with 'flyer' and 'whatsapp_message' keys
    """
    # Language mapping
    lang_names = {
        "en": "English",
        "hi": "Hindi",
        "ta": "Tamil",
        "te": "Telugu",
        "mr": "Marathi",
        "bn": "Bengali"
    }
    language_name = lang_names.get(language_code, "English")
    
    system_prompt = f"""You are a marketing expert specializing in rural Indian markets.
Create simple, culturally appropriate marketing content in {language_name}."""
    
    prompt = f"""Based on this business profile, create marketing content in {language_name}:

Profile: {user_profile_text}

Create two pieces of marketing content:

1. FLYER TEXT (50-75 words): Catchy headline, key benefits, call-to-action. Format for printing/social media.

2. WHATSAPP MESSAGE (30-40 words): Short, personal message to send to potential customers in the local community.

Return as JSON:
{{
  "flyer": "flyer text here",
  "whatsapp_message": "WhatsApp message here"
}}

Make content culturally relevant, use simple language, and focus on practical benefits for rural customers."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=800)
    return result


def find_finance_options(user_profile_text: str) -> Dict[str, Any]:
    """
    Find relevant financing schemes and provide recommendations using RAG.
    
    Args:
        user_profile_text: Entrepreneur profile with budget, sector, demographics
    
    Returns:
        Dictionary with matched schemes and recommendations
    """
    # Step 1: Search vector DB for relevant schemes
    matched_schemes = search_schemes(user_profile_text, k=3)
    
    if not matched_schemes:
        return {
            "matched_schemes": [],
            "recommendation": "No matching schemes found. Please check if schemes database is populated.",
            "application_tips": []
        }
    
    # Step 2: Use LLM to analyze matches and provide recommendations
    schemes_context = "\n\n".join([
        f"Scheme {i+1}: {s['title']}\n"
        f"Budget Range: ₹{s['min_budget']:,} - ₹{s['max_budget']:,}\n"
        f"Target: {s['target_audience']}\n"
        f"Description: {s['description']}\n"
        f"Link: {s['link']}"
        for i, s in enumerate(matched_schemes)
    ])
    
    system_prompt = """You are a financial advisor specializing in government schemes for rural entrepreneurs in India.
Provide clear, actionable advice on which schemes to apply for and how to prepare applications."""
    
    prompt = f"""Analyze these financing schemes for this entrepreneur:

ENTREPRENEUR PROFILE:
{user_profile_text}

MATCHED SCHEMES:
{schemes_context}

Provide analysis in JSON format:
{{
  "top_recommendation": "name of best scheme and why",
  "application_tips": ["tip 1", "tip 2", "tip 3"],
  "eligibility_checklist": ["requirement 1", "requirement 2"],
  "estimated_timeline": "how long to get funding"
}}

Be specific and practical."""
    
    analysis = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1000)
    
    # Combine results
    return {
        "matched_schemes": matched_schemes,
        "analysis": analysis
    }


# Example usage for testing
if __name__ == "__main__":
    print("Testing AI Pipeline functions...\n")
    
    # Sample user profile
    test_profile = """
    I am a 32-year-old woman from rural Maharashtra with experience in tailoring.
    I want to start a small garment manufacturing unit employing 5 local women.
    I have ₹1 lakh savings and need ₹3-4 lakhs more for equipment and working capital.
    I belong to the general category.
    """
    
    # Test 1: Business Plan Generation
    print("=" * 60)
    print("TEST 1: Generating Business Plan")
    print("=" * 60)
    plan = generate_business_plan(test_profile)
    print(json.dumps(plan, indent=2, ensure_ascii=False)[:500] + "...")
    
    # Test 2: Marketing Content
    print("\n" + "=" * 60)
    print("TEST 2: Generating Marketing Content")
    print("=" * 60)
    marketing = generate_marketing_content(test_profile, language_code="en")
    print(json.dumps(marketing, indent=2, ensure_ascii=False))
    
    # Test 3: Finance Options
    print("\n" + "=" * 60)
    print("TEST 3: Finding Finance Options")
    print("=" * 60)
    finance = find_finance_options(test_profile)
    print(f"Found {len(finance['matched_schemes'])} schemes")
    if finance['matched_schemes']:
        print(f"Top scheme: {finance['matched_schemes'][0]['title']}")