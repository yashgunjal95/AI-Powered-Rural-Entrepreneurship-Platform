#sustainability.py
"""
Sustainability advisor module for SDG mapping and eco-friendly recommendations.
Analyzes environmental impact and suggests green practices for rural businesses.
"""

import json
from typing import Dict, Any, List, Optional
from groq_client import call_llm, call_llm_json


# UN SDG definitions for reference
SDG_DATABASE = {
    1: {"name": "No Poverty", "keywords": ["employment", "income", "livelihood", "rural"]},
    2: {"name": "Zero Hunger", "keywords": ["agriculture", "food", "nutrition", "farming"]},
    3: {"name": "Good Health", "keywords": ["health", "wellness", "sanitation", "organic"]},
    5: {"name": "Gender Equality", "keywords": ["women", "girl", "female", "empowerment"]},
    6: {"name": "Clean Water", "keywords": ["water", "sanitation", "hygiene", "conservation"]},
    7: {"name": "Affordable Energy", "keywords": ["solar", "renewable", "energy", "biogas"]},
    8: {"name": "Decent Work", "keywords": ["employment", "fair wage", "working conditions"]},
    9: {"name": "Industry Innovation", "keywords": ["technology", "innovation", "infrastructure"]},
    10: {"name": "Reduced Inequalities", "keywords": ["SC/ST", "inclusion", "accessibility"]},
    11: {"name": "Sustainable Cities", "keywords": ["urban", "transport", "waste management"]},
    12: {"name": "Responsible Consumption", "keywords": ["waste", "recycling", "circular economy"]},
    13: {"name": "Climate Action", "keywords": ["climate", "carbon", "emissions", "mitigation"]},
    15: {"name": "Life on Land", "keywords": ["biodiversity", "forest", "ecosystem", "soil"]}
}


def map_business_to_sdgs(
    user_profile_text: str,
    business_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Map business activities to relevant UN Sustainable Development Goals.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with SDG mapping and alignment scores
    """
    business_summary = f"Business: {business_plan.get('business_name', 'N/A')}, "
    business_summary += f"Type: {business_plan.get('business_type', 'N/A')}, "
    business_summary += f"Summary: {business_plan.get('executive_summary', 'N/A')}"
    
    system_prompt = """You are a sustainability consultant specializing in UN SDGs and rural development.
Map businesses to relevant SDGs with specific alignment and impact pathways."""
    
    prompt = f"""Map this rural business to UN Sustainable Development Goals:

PROFILE: {user_profile_text}

BUSINESS: {business_summary}

Provide SDG mapping in JSON format:
{{
  "primary_sdgs": [
    {{
      "sdg_number": 1,
      "sdg_name": "No Poverty",
      "alignment_score": 0.85,
      "impact_pathway": "Creates employment for 5 rural women, providing sustainable income",
      "measurement_metrics": ["Number of jobs created", "Average monthly income"],
      "current_impact": "Direct employment for 5 people",
      "potential_impact": "Scale to 20 jobs within 2 years"
    }},
    {{
      "sdg_number": 8,
      "sdg_name": "Decent Work and Economic Growth",
      "alignment_score": 0.90,
      "impact_pathway": "Fair wages, safe working conditions, skill development",
      "measurement_metrics": ["Wage levels vs minimum wage", "Safety incidents", "Training hours"],
      "current_impact": "Fair wages above minimum wage",
      "potential_impact": "Skill training for 10 workers annually"
    }}
  ],
  "secondary_sdgs": [
    {{
      "sdg_number": 5,
      "sdg_name": "Gender Equality",
      "alignment_score": 0.75,
      "impact_pathway": "Women-focused employment and empowerment"
    }},
    {{
      "sdg_number": 12,
      "sdg_name": "Responsible Consumption and Production",
      "alignment_score": 0.60,
      "impact_pathway": "Potential for sustainable practices"
    }}
  ],
  "overall_sdg_score": 78,
  "sdg_reporting_template": "Template for tracking and reporting SDG impact",
  "improvement_areas": [
    "Adopt renewable energy to enhance climate action (SDG 13)",
    "Implement waste reduction to strengthen SDG 12"
  ]
}}

Alignment scores: 0-1 scale. Focus on measurable, achievable impacts for rural India."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1400)
    return result


def generate_eco_recommendations(
    user_profile_text: str,
    business_type: str
) -> Dict[str, Any]:
    """
    Generate eco-friendly recommendations tailored to business type.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_type: Type of business
    
    Returns:
        Dictionary with actionable eco recommendations
    """
    system_prompt = """You are an environmental consultant for rural businesses.
Provide practical, cost-effective eco-friendly recommendations suitable for rural India."""
    
    prompt = f"""Provide eco-friendly recommendations for this business:

PROFILE: {user_profile_text}
BUSINESS TYPE: {business_type}

Generate recommendations in JSON format:
{{
  "energy_efficiency": [
    {{
      "recommendation": "Install 3kW solar panel system",
      "cost": 150000,
      "annual_savings": 30000,
      "payback_period": "5 years",
      "environmental_benefit": "Reduce 3 tons CO2 annually",
      "difficulty": "Medium",
      "priority": "High"
    }},
    {{
      "recommendation": "Use LED lighting throughout facility",
      "cost": 10000,
      "annual_savings": 8000,
      "payback_period": "15 months",
      "environmental_benefit": "60% energy reduction in lighting",
      "difficulty": "Easy",
      "priority": "High"
    }}
  ],
  "water_conservation": [
    {{
      "recommendation": "Install rainwater harvesting system",
      "cost": 40000,
      "annual_savings": 12000,
      "payback_period": "3.5 years",
      "environmental_benefit": "Save 50,000 liters annually",
      "difficulty": "Medium",
      "priority": "Medium"
    }}
  ],
  "waste_management": [
    {{
      "recommendation": "Composting organic waste",
      "cost": 5000,
      "annual_savings": 15000,
      "payback_period": "4 months",
      "environmental_benefit": "Zero organic waste to landfill",
      "difficulty": "Easy",
      "priority": "High"
    }}
  ],
  "sustainable_sourcing": [
    {{
      "recommendation": "Source raw materials locally within 50km",
      "cost": 0,
      "annual_savings": 20000,
      "payback_period": "Immediate",
      "environmental_benefit": "Reduce transport emissions by 40%",
      "difficulty": "Easy",
      "priority": "High"
    }}
  ],
  "green_certifications": [
    "Organic certification - Cost: ₹15,000/year",
    "Energy Star rating - Enhances brand value"
  ],
  "total_implementation_cost": 220000,
  "total_annual_savings": 85000,
  "overall_payback": "2.6 years",
  "co2_reduction_tons_per_year": 4.5,
  "quick_wins": ["LED lighting", "Composting", "Local sourcing"]
}}

All costs in INR. Focus on high-impact, low-cost interventions first."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1400)
    return result


def calculate_carbon_footprint(
    business_activities: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Estimate carbon footprint for rural business activities.
    
    Args:
        business_activities: Dictionary with activity details (energy, transport, etc.)
    
    Returns:
        Dictionary with carbon footprint analysis
    """
    # Emission factors (kg CO2 per unit)
    EMISSION_FACTORS = {
        'electricity_kwh': 0.82,        # Grid electricity in India
        'diesel_liter': 2.68,            # Diesel combustion
        'petrol_liter': 2.31,            # Petrol combustion
        'lpg_kg': 3.0,                   # LPG combustion
        'transport_km': 0.12,            # Road transport per km
        'wood_kg': 1.8                   # Biomass burning
    }
    
    emissions = {}
    total_emissions = 0
    
    for activity, amount in business_activities.items():
        factor = EMISSION_FACTORS.get(activity, 0)
        emission = amount * factor
        emissions[activity] = {
            'amount': amount,
            'unit': activity.split('_')[-1],
            'emission_kg_co2': round(emission, 2),
            'emission_factor': factor
        }
        total_emissions += emission
    
    # Calculate per capita if employees known
    employees = business_activities.get('employees', 1)
    per_capita = total_emissions / employees
    
    # Benchmarking
    if total_emissions < 1000:
        category = "Very Low"
        rating = "Excellent"
    elif total_emissions < 5000:
        category = "Low"
        rating = "Good"
    elif total_emissions < 10000:
        category = "Medium"
        rating = "Moderate"
    else:
        category = "High"
        rating = "Needs Improvement"
    
    return {
        'total_emissions_kg_co2_per_year': round(total_emissions, 2),
        'total_emissions_tons_co2': round(total_emissions / 1000, 2),
        'per_capita_kg_co2': round(per_capita, 2),
        'category': category,
        'rating': rating,
        'emissions_breakdown': emissions,
        'offset_recommendations': [
            f"Plant {int(total_emissions / 20)} trees to offset emissions",
            "Switch to renewable energy to reduce by 60%",
            "Optimize transport routes to cut emissions by 20%"
        ],
        'comparison': f"Average rural business: ~5,000 kg CO2/year. You are at {total_emissions:,.0f} kg.",
        'reduction_target': f"Target: Reduce to {total_emissions * 0.7:,.0f} kg (30% reduction) within 2 years"
    }


def generate_sustainability_report(
    business_name: str,
    sdg_mapping: Dict[str, Any],
    eco_score: int
) -> str:
    """
    Generate a formatted sustainability report.
    
    Args:
        business_name: Name of business
        sdg_mapping: SDG mapping results
        eco_score: Eco score (0-100)
    
    Returns:
        Formatted text report
    """
    report = f"""
SUSTAINABILITY REPORT
{'=' * 60}
Business: {business_name}
Eco Score: {eco_score}/100

UN SDG ALIGNMENT
{'=' * 60}
"""
    
    primary_sdgs = sdg_mapping.get('primary_sdgs', [])
    for sdg in primary_sdgs:
        report += f"\n✓ SDG {sdg['sdg_number']}: {sdg['sdg_name']}\n"
        report += f"  Alignment: {sdg['alignment_score']*100:.0f}%\n"
        report += f"  Impact: {sdg['impact_pathway']}\n"
    
    report += f"\nOverall SDG Score: {sdg_mapping.get('overall_sdg_score', 0)}/100\n"
    report += "\nThis business contributes to sustainable development through job creation,\n"
    report += "environmental stewardship, and community empowerment.\n"
    
    return report


if __name__ == "__main__":
    print("Testing Sustainability Module...\n")
    
    test_profile = """
    Women-led organic farming cooperative in rural Tamil Nadu.
    Growing vegetables using sustainable practices.
    Employing 10 local women from marginalized communities.
    """
    
    test_plan = {
        'business_name': 'Green Earth Organics',
        'business_type': 'agriculture',
        'executive_summary': 'Organic vegetable farming with women empowerment focus'
    }
    
    # Test SDG mapping
    print("=" * 60)
    print("TEST 1: SDG Mapping")
    print("=" * 60)
    sdg_map = map_business_to_sdgs(test_profile, test_plan)
    print(f"Overall SDG Score: {sdg_map.get('overall_sdg_score', 0)}/100")
    print(f"Primary SDGs: {len(sdg_map.get('primary_sdgs', []))}")
    
    # Test carbon footprint
    print("\n" + "=" * 60)
    print("TEST 2: Carbon Footprint")
    print("=" * 60)
    activities = {
        'electricity_kwh': 2400,      # Annual electricity
        'diesel_liter': 500,          # Annual diesel
        'transport_km': 5000,         # Annual transport
        'employees': 10
    }
    carbon = calculate_carbon_footprint(activities)
    print(f"Total emissions: {carbon['total_emissions_tons_co2']} tons CO2/year")
    print(f"Rating: {carbon['rating']}")
    
    # Test report generation
    print("\n" + "=" * 60)
    print("TEST 3: Sustainability Report")
    print("=" * 60)
    report = generate_sustainability_report('Green Earth Organics', sdg_map, 78)
    print(report[:300] + "...")