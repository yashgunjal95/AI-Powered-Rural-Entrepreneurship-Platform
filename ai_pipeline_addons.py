#ai_pipeline_addons.py
"""
Add-on AI Pipeline features for extended functionality.
Includes risk assessment, sustainability analysis, mentor matching, and collaborative opportunities.
"""

import json
from typing import Dict, Any, List, Optional

from groq_client import call_llm, call_llm_json
from vectorstore import search_mentors


def assess_business_risk(user_profile_text: str, business_plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Assess business risks and provide mitigation strategies.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with risk analysis and mitigation strategies
    """
    system_prompt = """You are a risk management consultant specializing in rural businesses in India.
Analyze potential risks comprehensively and provide practical mitigation strategies."""
    
    business_summary = f"Business: {business_plan.get('business_name', 'N/A')}, "
    business_summary += f"Type: {business_plan.get('business_type', 'N/A')}, "
    business_summary += f"Budget: ₹{business_plan.get('startup_costs', {}).get('total', 0):,}"
    
    prompt = f"""Analyze risks for this rural business:

PROFILE: {user_profile_text}

BUSINESS PLAN: {business_summary}

Provide comprehensive risk assessment in JSON format:
{{
  "overall_risk_score": 0.65,
  "risk_level": "Medium",
  "risk_categories": {{
    "market_risk": {{"score": 0.6, "description": "Competition and demand uncertainty"}},
    "financial_risk": {{"score": 0.7, "description": "Cash flow and funding gaps"}},
    "operational_risk": {{"score": 0.5, "description": "Supply chain and labor issues"}},
    "regulatory_risk": {{"score": 0.4, "description": "Licensing and compliance"}},
    "environmental_risk": {{"score": 0.8, "description": "Weather and climate impacts"}}
  }},
  "top_3_risks": [
    {{"risk": "Seasonal demand fluctuation", "impact": "High", "probability": "High"}},
    {{"risk": "Working capital shortage", "impact": "High", "probability": "Medium"}},
    {{"risk": "Raw material price volatility", "impact": "Medium", "probability": "High"}}
  ],
  "mitigation_strategies": [
    "Build 3-month cash reserve for operational buffer",
    "Diversify product offerings to reduce seasonal impact",
    "Establish multiple supplier relationships"
  ],
  "insurance_recommendations": ["Crop insurance", "Business interruption insurance"],
  "contingency_plan": "Maintain alternative income source for first 6 months"
}}

Risk scores: 0-1 scale. Consider rural India context, seasonal factors, and local challenges."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    return result


def analyze_sustainability(user_profile_text: str, business_plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze business sustainability and map to UN SDGs.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with SDG mapping and eco-recommendations
    """
    system_prompt = """You are a sustainability consultant specializing in rural development and UN SDGs.
Map businesses to relevant SDGs and provide actionable eco-friendly recommendations."""
    
    business_summary = f"{business_plan.get('business_name', 'N/A')} - {business_plan.get('business_type', 'N/A')}"
    
    prompt = f"""Analyze sustainability for this rural business:

PROFILE: {user_profile_text}

BUSINESS: {business_summary}

Provide sustainability analysis in JSON format:
{{
  "primary_sdgs": [
    {{"sdg_number": 1, "sdg_name": "No Poverty", "alignment_score": 0.85, "how": "Creates rural employment"}},
    {{"sdg_number": 8, "sdg_name": "Decent Work", "alignment_score": 0.90, "how": "Fair wages for women workers"}}
  ],
  "secondary_sdgs": [
    {{"sdg_number": 12, "sdg_name": "Responsible Consumption", "alignment_score": 0.60}}
  ],
  "eco_score": 65,
  "environmental_impact": {{
    "carbon_footprint": "Low",
    "waste_generation": "Moderate",
    "resource_usage": "Sustainable"
  }},
  "eco_recommendations": [
    "Use solar panels to reduce energy costs by 40%",
    "Implement rainwater harvesting for production needs",
    "Source materials from local suppliers to reduce transport emissions",
    "Adopt zero-waste packaging using biodegradable materials"
  ],
  "green_certifications": ["Organic certification", "Fair Trade potential"],
  "community_impact": "Positive - employs local women, preserves traditional skills",
  "long_term_viability": "High - addresses genuine local need with sustainable model"
}}

Eco score: 0-100. Consider rural context, local resources, and practical feasibility."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    return result


def find_mentor_matches(user_profile_text: str) -> Dict[str, Any]:
    """
    Find and match mentors using RAG and scoring algorithm.
    
    Args:
        user_profile_text: Entrepreneur profile with expertise needs
    
    Returns:
        Dictionary with matched mentors and recommendations
    """
    # Search mentor database
    matched_mentors = search_mentors(user_profile_text, k=3)
    
    if not matched_mentors:
        return {
            "matched_mentors": [],
            "recommendation": "No mentors found. Please ensure mentor database is loaded."
        }
    
    # Build context for LLM analysis
    mentors_context = "\n\n".join([
        f"Mentor {i+1}: {m['name']}\n"
        f"Location: {m['location']}\n"
        f"Experience: {m['experience_years']} years\n"
        f"Languages: {', '.join(m['languages'])}\n"
        f"Availability: {m['availability']}\n"
        f"Profile: {m['profile']}\n"
        f"Match Score: {m['match_score']:.2%}"
        for i, m in enumerate(matched_mentors)
    ])
    
    system_prompt = """You are a mentorship coordinator connecting rural entrepreneurs with experienced mentors.
Provide personalized mentor recommendations with clear action steps."""
    
    prompt = f"""Match mentors for this entrepreneur:

ENTREPRENEUR PROFILE:
{user_profile_text}

MATCHED MENTORS:
{mentors_context}

Provide mentorship recommendations in JSON format:
{{
  "best_match": {{"mentor_name": "Name", "why": "Specific reasons for best fit"}},
  "engagement_plan": [
    "Schedule initial 30-min video call to discuss goals",
    "Monthly check-ins for first 3 months",
    "Mentor to provide market linkage introductions"
  ],
  "learning_objectives": ["Objective 1", "Objective 2", "Objective 3"],
  "expected_outcomes": "Concrete outcomes from mentorship",
  "backup_mentors": ["Mentor 2 name", "Mentor 3 name"]
}}

Be specific about how mentorship will help the entrepreneur succeed."""
    
    analysis = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=800)
    
    return {
        "matched_mentors": matched_mentors,
        "analysis": analysis
    }


def suggest_collaborations(user_profile_text: str, business_plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Suggest cooperative and cluster opportunities for collaboration.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with collaboration opportunities
    """
    system_prompt = """You are a cooperative development specialist for rural India.
Identify practical collaboration opportunities that leverage collective strength."""
    
    business_type = business_plan.get('business_type', 'general business')
    
    prompt = f"""Suggest collaboration opportunities for this rural entrepreneur:

PROFILE: {user_profile_text}

BUSINESS TYPE: {business_type}

Provide collaboration suggestions in JSON format:
{{
  "cooperative_model": "Producer cooperative or buying group",
  "cluster_opportunity": "Join existing cluster or form new one",
  "collaboration_benefits": [
    "Bulk purchasing reduces input costs by 20-30%",
    "Shared marketing and branding reduces individual cost",
    "Collective bargaining power with buyers"
  ],
  "potential_partners": [
    {{"type": "Similar businesses", "benefit": "Bulk procurement and shared logistics"}},
    {{"type": "Complementary businesses", "benefit": "Cross-promotion and bundled offerings"}},
    {{"type": "Local SHGs", "benefit": "Skill sharing and labor pooling"}}
  ],
  "action_steps": [
    "Identify 5-10 similar businesses in 20km radius",
    "Organize initial meeting to discuss common challenges",
    "Form informal group and register as cooperative within 6 months"
  ],
  "government_support": "NABARD provides support for FPO/cooperative formation",
  "estimated_savings": "15-25% reduction in operational costs through collaboration"
}}

Focus on practical, implementable collaboration models for rural context."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1000)
    return result


if __name__ == "__main__":
    print("Testing Add-on AI Pipeline functions...\n")
    
    test_profile = """
    30-year-old farmer from rural Karnataka wanting to start organic vegetable farming.
    Need help with sustainable practices and market connections.
    Budget: ₹3 lakhs. Experience in traditional farming.
    """
    
    test_plan = {
        "business_name": "Green Valley Organic Farm",
        "business_type": "agriculture",
        "startup_costs": {"total": 300000}
    }
    
    print("=" * 60)
    print("TEST 1: Risk Assessment")
    print("=" * 60)
    risk = assess_business_risk(test_profile, test_plan)
    print(f"Risk Level: {risk.get('risk_level', 'N/A')}")
    print(f"Top Risks: {len(risk.get('top_3_risks', []))}")
    
    print("\n" + "=" * 60)
    print("TEST 2: Sustainability Analysis")
    print("=" * 60)
    sustainability = analyze_sustainability(test_profile, test_plan)
    print(f"Eco Score: {sustainability.get('eco_score', 0)}/100")
    print(f"Primary SDGs: {len(sustainability.get('primary_sdgs', []))}")
    
    print("\n" + "=" * 60)
    print("TEST 3: Mentor Matching")
    print("=" * 60)
    mentors = find_mentor_matches(test_profile)
    print(f"Matched Mentors: {len(mentors.get('matched_mentors', []))}")
    
    print("\n" + "=" * 60)
    print("TEST 4: Collaboration Suggestions")
    print("=" * 60)
    collab = suggest_collaborations(test_profile, test_plan)
    print(f"Cooperative Model: {collab.get('cooperative_model', 'N/A')}")