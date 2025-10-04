#community.py
"""
Community and collaboration module for suggesting cooperative models and cluster opportunities.
Helps rural entrepreneurs identify collaboration potential and form collectives.
"""

import json
from typing import Dict, Any, List, Optional
from groq_client import call_llm, call_llm_json


def analyze_cluster_potential(
    user_profile_text: str,
    business_type: str,
    location: str
) -> Dict[str, Any]:
    """
    Analyze potential for cluster formation based on business type and location.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_type: Type of business (agriculture, handicraft, etc.)
        location: Geographic location
    
    Returns:
        Dictionary with cluster analysis and recommendations
    """
    system_prompt = """You are a rural development specialist focusing on cluster and cooperative models.
Analyze cluster potential based on business type, location, and market dynamics."""
    
    prompt = f"""Analyze cluster formation potential for this entrepreneur:

PROFILE: {user_profile_text}
BUSINESS TYPE: {business_type}
LOCATION: {location}

Provide cluster analysis in JSON format:
{{
  "cluster_viability": "High/Medium/Low",
  "cluster_type": "Industrial cluster, Agricultural cluster, or Artisan cluster",
  "estimated_cluster_size": "10-20 businesses",
  "geographic_radius": "15-20 km",
  "core_activities": ["Shared procurement", "Joint marketing", "Knowledge sharing"],
  "benefits": [
    "20-30% reduction in input costs through bulk buying",
    "Better access to buyers and markets",
    "Shared infrastructure reduces individual costs"
  ],
  "challenges": [
    "Coordination among members",
    "Trust building takes time",
    "Need for professional management"
  ],
  "similar_businesses_nearby": "Estimate number of similar businesses in area",
  "action_plan": [
    "Conduct survey of similar businesses within 20km",
    "Organize informal meeting with 5-10 potential partners",
    "Form cluster committee with 3-5 core members"
  ],
  "government_schemes": ["SFURTI scheme for cluster development", "NABARD support for agri-clusters"],
  "success_examples": "Example of similar successful cluster in India"
}}

Consider rural India context, connectivity, and local market dynamics."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1000)
    return result


def suggest_cooperative_model(
    user_profile_text: str,
    business_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Suggest appropriate cooperative model for the business.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with cooperative model recommendations
    """
    business_summary = f"Business: {business_plan.get('business_name', 'N/A')}, "
    business_summary += f"Type: {business_plan.get('business_type', 'N/A')}"
    
    system_prompt = """You are a cooperative formation expert specializing in rural India.
Recommend practical cooperative models that leverage collective strength."""
    
    prompt = f"""Suggest cooperative model for this entrepreneur:

PROFILE: {user_profile_text}

BUSINESS: {business_summary}

Provide cooperative recommendation in JSON format:
{{
  "recommended_model": "Producer Cooperative / Consumer Cooperative / Worker Cooperative",
  "model_description": "Brief explanation of how this model works",
  "minimum_members": 10,
  "governance_structure": "Democratic governance with elected board",
  "capital_requirements": {{
    "share_capital_per_member": 5000,
    "working_capital": 100000,
    "infrastructure_fund": 50000
  }},
  "benefits_for_members": [
    "Fair prices for produce",
    "Access to bulk inputs at lower cost",
    "Collective bargaining power"
  ],
  "registration_process": [
    "Form provisional committee with 10 members",
    "Register under Multi-State Cooperative Societies Act",
    "Obtain necessary licenses and registrations"
  ],
  "operational_model": "How the cooperative will function day-to-day",
  "revenue_sharing": "Profit distribution mechanism based on participation",
  "support_available": ["NCDC loans for cooperatives", "Training from NABARD"],
  "timeline": "6-9 months from formation to operations",
  "risk_mitigation": "How cooperative structure reduces individual risk"
}}

Focus on proven models successful in rural India."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    return result


def identify_partnership_opportunities(
    user_profile_text: str,
    business_type: str
) -> Dict[str, Any]:
    """
    Identify potential partnership and collaboration opportunities.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_type: Type of business
    
    Returns:
        Dictionary with partnership recommendations
    """
    system_prompt = """You are a business partnership consultant for rural entrepreneurs.
Identify strategic partnerships that create mutual value."""
    
    prompt = f"""Identify partnership opportunities for this entrepreneur:

PROFILE: {user_profile_text}
BUSINESS TYPE: {business_type}

Provide partnership analysis in JSON format:
{{
  "upstream_partners": [
    {{"type": "Input suppliers", "benefit": "Stable supply at negotiated prices", "approach": "Long-term contracts"}},
    {{"type": "Technology providers", "benefit": "Access to modern equipment", "approach": "Lease or revenue-sharing"}}
  ],
  "downstream_partners": [
    {{"type": "Retailers/Distributors", "benefit": "Guaranteed offtake", "approach": "Supply agreements"}},
    {{"type": "Export houses", "benefit": "Access to premium markets", "approach": "Quality certification partnership"}}
  ],
  "horizontal_partners": [
    {{"type": "Similar businesses", "benefit": "Shared logistics and marketing", "approach": "Form collective"}},
    {{"type": "Complementary businesses", "benefit": "Cross-promotion", "approach": "Joint offerings"}}
  ],
  "institutional_partners": [
    {{"type": "Local colleges/ITIs", "benefit": "Skilled labor and innovation", "approach": "Internship programs"}},
    {{"type": "NGOs", "benefit": "Capacity building and market linkages", "approach": "Partnership MoU"}}
  ],
  "priority_partnerships": [
    "Most critical partnership to pursue first",
    "Second priority partnership"
  ],
  "partnership_criteria": "What to look for in a good partner",
  "negotiation_tips": ["Tip 1", "Tip 2", "Tip 3"]
}}

Focus on partnerships practical for rural entrepreneurs."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1000)
    return result


def calculate_collaboration_savings(
    individual_costs: Dict[str, float],
    num_members: int = 10
) -> Dict[str, Any]:
    """
    Calculate potential cost savings through collaboration.
    
    Args:
        individual_costs: Dictionary of cost items (procurement, marketing, etc.)
        num_members: Number of members in collective
    
    Returns:
        Dictionary with savings analysis
    """
    savings_rates = {
        'procurement': 0.25,  # 25% savings on bulk buying
        'marketing': 0.40,    # 40% savings on shared marketing
        'logistics': 0.30,    # 30% savings on shared transport
        'storage': 0.35,      # 35% savings on shared storage
        'equipment': 0.50,    # 50% savings on shared equipment
        'training': 0.60      # 60% savings on group training
    }
    
    total_individual_cost = sum(individual_costs.values())
    total_savings = 0
    itemized_savings = {}
    
    for item, cost in individual_costs.items():
        savings_rate = savings_rates.get(item, 0.20)  # Default 20%
        savings = cost * savings_rate
        total_savings += savings
        itemized_savings[item] = {
            'individual_cost': round(cost, 2),
            'savings_rate': f"{savings_rate*100:.0f}%",
            'savings_amount': round(savings, 2),
            'collaborative_cost': round(cost - savings, 2)
        }
    
    savings_percentage = (total_savings / total_individual_cost) * 100 if total_individual_cost > 0 else 0
    
    annual_savings_per_member = total_savings * 12
    collective_annual_savings = annual_savings_per_member * num_members
    
    return {
        'num_members': num_members,
        'individual_monthly_cost': round(total_individual_cost, 2),
        'collaborative_monthly_cost': round(total_individual_cost - total_savings, 2),
        'monthly_savings_per_member': round(total_savings, 2),
        'savings_percentage': round(savings_percentage, 2),
        'annual_savings_per_member': round(annual_savings_per_member, 2),
        'collective_annual_savings': round(collective_annual_savings, 2),
        'itemized_savings': itemized_savings,
        'recommendation': f"By collaborating with {num_members} members, save ₹{total_savings:,.0f}/month ({savings_percentage:.0f}%). "
                         f"Annual savings: ₹{annual_savings_per_member:,.0f} per member."
    }


if __name__ == "__main__":
    print("Testing Community & Collaboration Module...\n")
    
    test_profile = """
    Small organic vegetable farmer in rural Maharashtra.
    Growing tomatoes, onions, and leafy vegetables on 2 acres.
    Facing challenges with input costs and market access.
    """
    
    # Test cluster analysis
    print("=" * 60)
    print("TEST 1: Cluster Potential Analysis")
    print("=" * 60)
    cluster = analyze_cluster_potential(test_profile, "agriculture", "Rural Maharashtra")
    print(f"Cluster Viability: {cluster.get('cluster_viability', 'N/A')}")
    print(f"Cluster Type: {cluster.get('cluster_type', 'N/A')}")
    
    # Test savings calculation
    print("\n" + "=" * 60)
    print("TEST 2: Collaboration Savings")
    print("=" * 60)
    costs = {
        'procurement': 15000,
        'marketing': 5000,
        'logistics': 8000,
        'storage': 3000
    }
    savings = calculate_collaboration_savings(costs, num_members=12)
    print(f"Monthly savings: ₹{savings['monthly_savings_per_member']:,.0f}")
    print(f"Savings percentage: {savings['savings_percentage']}%")