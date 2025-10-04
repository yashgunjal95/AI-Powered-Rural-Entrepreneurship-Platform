#risk_assessor.py
"""
Risk assessment and mitigation module for rural businesses.
Analyzes multiple risk categories and provides actionable mitigation strategies.
"""

import json
from typing import Dict, Any, List, Optional
from groq_client import call_llm, call_llm_json


def assess_comprehensive_risk(
    user_profile_text: str,
    business_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Perform comprehensive risk assessment across multiple categories.
    
    Args:
        user_profile_text: Entrepreneur profile
        business_plan: Generated business plan
    
    Returns:
        Dictionary with detailed risk analysis
    """
    business_summary = f"Business: {business_plan.get('business_name', 'N/A')}, "
    business_summary += f"Type: {business_plan.get('business_type', 'N/A')}, "
    business_summary += f"Budget: ₹{business_plan.get('startup_costs', {}).get('total', 0):,}, "
    business_summary += f"Location: Extract from profile"
    
    system_prompt = """You are a risk management consultant for rural businesses in India.
Provide comprehensive, practical risk assessment with specific mitigation strategies."""
    
    prompt = f"""Assess all business risks comprehensively:

PROFILE: {user_profile_text}

BUSINESS: {business_summary}

Provide detailed risk assessment in JSON format:
{{
  "overall_risk_score": 0.62,
  "risk_level": "Medium",
  "confidence": "High",
  "risk_categories": {{
    "market_risk": {{
      "score": 0.65,
      "level": "Medium-High",
      "factors": [
        "Seasonal demand fluctuation in agriculture",
        "Competition from established players",
        "Price volatility in commodity markets"
      ],
      "impact": "High - Could affect revenue by 30-40%",
      "probability": "High - 60-70% likelihood",
      "mitigation": [
        "Diversify product portfolio to reduce seasonal impact",
        "Lock in advance orders during peak season",
        "Develop value-added products for off-season"
      ]
    }},
    "financial_risk": {{
      "score": 0.70,
      "level": "High",
      "factors": [
        "Limited working capital buffer",
        "Delayed customer payments",
        "Rising input costs"
      ],
      "impact": "Critical - Could cause business failure",
      "probability": "Medium - 40-50% likelihood",
      "mitigation": [
        "Maintain 3-month operating expense reserve",
        "Implement advance payment policy",
        "Negotiate fixed-price contracts with suppliers"
      ]
    }},
    "operational_risk": {{
      "score": 0.55,
      "level": "Medium",
      "factors": [
        "Dependence on manual labor",
        "Limited backup for key processes",
        "Supply chain disruptions"
      ],
      "impact": "Medium - Operational delays",
      "probability": "Medium - 40% likelihood",
      "mitigation": [
        "Cross-train workers on multiple tasks",
        "Identify backup suppliers within 50km",
        "Invest in basic mechanization"
      ]
    }},
    "regulatory_risk": {{
      "score": 0.45,
      "level": "Low-Medium",
      "factors": [
        "Changing food safety regulations",
        "GST compliance requirements",
        "Labor law compliance"
      ],
      "impact": "Medium - Fines and delays",
      "probability": "Low - 20-30% likelihood",
      "mitigation": [
        "Hire part-time accountant for compliance",
        "Obtain all licenses proactively",
        "Stay updated via industry associations"
      ]
    }},
    "environmental_risk": {{
      "score": 0.75,
      "level": "High",
      "factors": [
        "Monsoon dependency for water",
        "Extreme temperature variations",
        "Pest and disease outbreaks"
      ],
      "impact": "High - Could destroy crops/inventory",
      "probability": "High - 60% likelihood in rural areas",
      "mitigation": [
        "Install rainwater harvesting and drip irrigation",
        "Use climate-resilient crop varieties",
        "Purchase crop/weather insurance"
      ]
    }},
    "technology_risk": {{
      "score": 0.50,
      "level": "Medium",
      "factors": [
        "Limited digital literacy",
        "Unreliable internet connectivity",
        "Technology adoption costs"
      ],
      "impact": "Medium - Missed market opportunities",
      "probability": "Medium - 50% likelihood",
      "mitigation": [
        "Start with basic mobile apps only",
        "Train one tech-savvy person as champion",
        "Use offline-capable tools"
      ]
    }}
  }},
  "top_5_risks": [
    {{
      "rank": 1,
      "risk": "Working capital shortage during off-season",
      "category": "Financial",
      "severity": "Critical",
      "likelihood": "High",
      "priority_score": 0.85
    }},
    {{
      "rank": 2,
      "risk": "Crop failure due to erratic monsoon",
      "category": "Environmental",
      "severity": "High",
      "likelihood": "High",
      "priority_score": 0.80
    }},
    {{
      "rank": 3,
      "risk": "Market price crash during harvest",
      "category": "Market",
      "severity": "High",
      "likelihood": "Medium",
      "priority_score": 0.70
    }},
    {{
      "rank": 4,
      "risk": "Key supplier unavailability",
      "category": "Operational",
      "severity": "Medium",
      "likelihood": "Medium",
      "priority_score": 0.55
    }},
    {{
      "rank": 5,
      "risk": "Non-compliance penalties",
      "category": "Regulatory",
      "severity": "Medium",
      "likelihood": "Low",
      "priority_score": 0.40
    }}
  ],
  "risk_mitigation_roadmap": [
    {{
      "phase": "Immediate (Month 1)",
      "actions": [
        "Secure working capital line of credit",
        "Purchase crop insurance",
        "Register for required licenses"
      ],
      "budget": 25000
    }},
    {{
      "phase": "Short-term (Month 2-3)",
      "actions": [
        "Install water conservation system",
        "Identify and onboard backup suppliers",
        "Set up basic accounting system"
      ],
      "budget": 60000
    }},
    {{
      "phase": "Medium-term (Month 4-6)",
      "actions": [
        "Diversify into 2 additional product lines",
        "Build 3-month cash reserve",
        "Implement quality control processes"
      ],
      "budget": 80000
    }}
  ],
  "insurance_recommendations": [
    {{"type": "Crop/Weather Insurance", "priority": "High", "annual_cost": 15000}},
    {{"type": "Business Liability Insurance", "priority": "Medium", "annual_cost": 8000}},
    {{"type": "Equipment Insurance", "priority": "Low", "annual_cost": 5000}}
  ],
  "contingency_fund_needed": 150000,
  "annual_risk_management_budget": 50000
}}

Risk scores: 0-1 scale. Be realistic about rural India challenges."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=2000)
    return result


def generate_crisis_response_plan(
    business_type: str,
    critical_risks: List[str]
) -> Dict[str, Any]:
    """
    Generate crisis response plan for identified critical risks.
    
    Args:
        business_type: Type of business
        critical_risks: List of critical risk scenarios
    
    Returns:
        Crisis response playbook
    """
    system_prompt = """You are a business continuity expert.
Create practical crisis response plans for rural entrepreneurs."""
    
    risks_text = "\n".join([f"- {risk}" for risk in critical_risks])
    
    prompt = f"""Create crisis response plan for {business_type}:

CRITICAL RISKS:
{risks_text}

Provide response plan in JSON format:
{{
  "crisis_scenarios": [
    {{
      "scenario": "Cash flow crisis - Unable to pay suppliers",
      "warning_signs": ["Delayed payments", "Low bank balance", "Supplier pressure"],
      "immediate_actions": [
        "Contact bank for emergency overdraft within 24 hours",
        "Negotiate payment extension with suppliers",
        "Liquidate slow-moving inventory at discount"
      ],
      "communication_plan": "Inform key stakeholders honestly about situation",
      "recovery_timeline": "2-4 weeks",
      "prevention": "Maintain minimum 2-month working capital reserve"
    }},
    {{
      "scenario": "Natural disaster - Crop/inventory destruction",
      "warning_signs": ["Weather alerts", "Pest outbreak reports"],
      "immediate_actions": [
        "File insurance claim immediately",
        "Salvage whatever possible",
        "Activate alternate sourcing plan"
      ],
      "communication_plan": "Inform customers about potential delays",
      "recovery_timeline": "1-3 months",
      "prevention": "Diversify sourcing, maintain insurance"
    }},
    {{
      "scenario": "Key person unavailability",
      "warning_signs": ["Single point dependency"],
      "immediate_actions": [
        "Activate succession plan",
        "Brief backup person immediately",
        "Inform customers and suppliers"
      ],
      "communication_plan": "Transparent communication with all parties",
      "recovery_timeline": "1-2 weeks",
      "prevention": "Cross-train team members, document processes"
    }}
  ],
  "emergency_contacts": [
    "Bank manager: [Phone]",
    "Insurance agent: [Phone]",
    "Mentor/advisor: [Phone]",
    "Industry association: [Phone]"
  ],
  "critical_documents_backup": [
    "Licenses and permits",
    "Financial records",
    "Customer/supplier contacts",
    "Insurance policies"
  ],
  "recovery_funding_sources": [
    "Emergency business loan",
    "Personal savings",
    "Family support",
    "Government disaster relief"
  ]
}}

Focus on practical, actionable steps for rural context."""
    
    result = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    return result


def calculate_risk_adjusted_returns(
    expected_annual_profit: float,
    risk_score: float,
    initial_investment: float
) -> Dict[str, Any]:
    """
    Calculate risk-adjusted return metrics.
    
    Args:
        expected_annual_profit: Expected profit per year
        risk_score: Overall risk score (0-1)
        initial_investment: Initial capital invested
    
    Returns:
        Risk-adjusted financial metrics
    """
    # Risk-free rate (government bonds) ~7%
    risk_free_rate = 0.07
    
    # Calculate expected return
    expected_return = expected_annual_profit / initial_investment if initial_investment > 0 else 0
    
    # Risk adjustment factor (higher risk = lower adjusted return)
    risk_adjustment = 1 - (risk_score * 0.5)  # Max 50% adjustment
    risk_adjusted_return = expected_return * risk_adjustment
    
    # Sharpe ratio approximation
    excess_return = risk_adjusted_return - risk_free_rate
    sharpe_ratio = excess_return / risk_score if risk_score > 0 else 0
    
    # Probability of loss
    probability_of_loss = risk_score * 0.6  # Approximate
    
    # Expected value considering risk
    expected_value = (expected_annual_profit * (1 - probability_of_loss)) - \
                     (initial_investment * 0.2 * probability_of_loss)  # Assume 20% loss if failed
    
    # Determine risk-adjusted viability
    if sharpe_ratio > 0.5 and risk_adjusted_return > 0.15:
        viability = "Highly Viable"
        recommendation = "Good risk-reward balance. Proceed with proper risk management."
    elif sharpe_ratio > 0.2 and risk_adjusted_return > 0.08:
        viability = "Viable with Caution"
        recommendation = "Acceptable but focus heavily on risk mitigation."
    else:
        viability = "Marginal"
        recommendation = "High risk relative to returns. Consider reducing risk or improving margins."
    
    return {
        "initial_investment": round(initial_investment, 2),
        "expected_annual_profit": round(expected_annual_profit, 2),
        "expected_return": round(expected_return * 100, 2),
        "risk_score": round(risk_score, 2),
        "risk_level": "High" if risk_score > 0.7 else "Medium" if risk_score > 0.4 else "Low",
        "risk_adjusted_return": round(risk_adjusted_return * 100, 2),
        "sharpe_ratio": round(sharpe_ratio, 2),
        "probability_of_loss": round(probability_of_loss * 100, 2),
        "expected_value": round(expected_value, 2),
        "viability": viability,
        "recommendation": recommendation,
        "risk_premium_required": round((expected_return - risk_free_rate) * 100, 2)
    }


if __name__ == "__main__":
    print("Testing Risk Assessor Module...\n")
    
    test_profile = """
    Small organic vegetable farmer in rural Maharashtra.
    Starting with 2 acres, investing ₹3 lakhs.
    Monsoon-dependent farming with limited irrigation.
    """
    
    test_plan = {
        'business_name': 'Green Valley Farms',
        'business_type': 'agriculture',
        'startup_costs': {'total': 300000}
    }
    
    # Test comprehensive risk assessment
    print("=" * 60)
    print("TEST 1: Comprehensive Risk Assessment")
    print("=" * 60)
    risk = assess_comprehensive_risk(test_profile, test_plan)
    print(f"Overall Risk Level: {risk.get('risk_level', 'N/A')}")
    print(f"Risk Score: {risk.get('overall_risk_score', 0)}")
    if risk.get('top_5_risks'):
        print(f"Top Risk: {risk['top_5_risks'][0]['risk']}")
    
    # Test risk-adjusted returns
    print("\n" + "=" * 60)
    print("TEST 2: Risk-Adjusted Returns")
    print("=" * 60)
    returns = calculate_risk_adjusted_returns(
        expected_annual_profit=120000,
        risk_score=0.65,
        initial_investment=300000
    )
    print(f"Expected Return: {returns['expected_return']}%")
    print(f"Risk-Adjusted Return: {returns['risk_adjusted_return']}%")
    print(f"Viability: {returns['viability']}")
    
    # Test crisis response plan
    print("\n" + "=" * 60)
    print("TEST 3: Crisis Response Plan")
    print("=" * 60)
    crisis_plan = generate_crisis_response_plan(
        "agriculture",
        ["Cash flow shortage", "Crop failure", "Market price crash"]
    )
    print(f"Scenarios covered: {len(crisis_plan.get('crisis_scenarios', []))}")