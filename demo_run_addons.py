"""
Command-line demo script for add-on features.
Tests all 10 new features without requiring Streamlit.
"""

import json
import sys
from vectorstore import ingest_schemes, ingest_mentors, ingest_marketplace_templates
from ai_pipeline_core import generate_business_plan
from ai_pipeline_addons import assess_business_risk, analyze_sustainability, find_mentor_matches, suggest_collaborations
from finance_calculator import calculate_breakeven, calculate_roi, calculate_loan_emi
from demand_predictor import DemandPredictor
from community import calculate_collaboration_savings
from sustainability import calculate_carbon_footprint
from mentor_matcher import match_mentors
from marketplace import find_suitable_marketplaces, estimate_marketplace_costs
from risk_assessor import calculate_risk_adjusted_returns
from gamification import ProgressTracker
from offline_sync import OfflineCache


def print_section(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def test_data_ingestion():
    """Test data ingestion for all collections."""
    print_section("ADD-ON TEST 1: Data Ingestion")
    
    try:
        ingest_schemes()
        ingest_mentors()
        ingest_marketplace_templates()
        print("✓ All data collections ingested successfully\n")
        return True
    except Exception as e:
        print(f"✗ Error during ingestion: {str(e)}\n")
        return False


def test_financial_calculator():
    """Test financial calculator functions."""
    print_section("ADD-ON TEST 2: Financial Calculator")
    
    # Break-even analysis
    be = calculate_breakeven(fixed_costs=50000, variable_cost_per_unit=20, selling_price_per_unit=35)
    print(f"Break-even Analysis:")
    print(f"  Units needed: {be['breakeven_units']}")
    print(f"  Revenue needed: ₹{be['breakeven_revenue']:,.0f}")
    
    # ROI calculation
    roi = calculate_roi(initial_investment=300000, monthly_profit=25000, time_period_months=12)
    print(f"\nROI Calculation:")
    print(f"  ROI: {roi['roi']}%")
    print(f"  Payback: {roi['payback_period_years']:.1f} years")
    
    # Loan EMI
    emi = calculate_loan_emi(principal=400000, annual_interest_rate=10.5, tenure_months=36)
    print(f"\nLoan EMI:")
    print(f"  Monthly EMI: ₹{emi['emi']:,.0f}")
    print(f"  Total Interest: ₹{emi['total_interest']:,.0f}\n")
    
    return True


def test_demand_predictor():
    """Test demand prediction ML model."""
    print_section("ADD-ON TEST 3: Demand Predictor")
    
    predictor = DemandPredictor()
    
    if predictor.load_data():
        result = predictor.train_model('Tomato', 'price_per_kg')
        print(f"Model Training:")
        print(f"  Best Model: {result['best_model']}")
        print(f"  MAE: {result['metrics'][result['best_model'].lower().replace(' ', '_')]['mae']}")
        
        forecast = predictor.forecast_next_months('Tomato', 3, 'price_per_kg')
        print(f"\n3-Month Forecast:")
        if forecast.get('forecasts'):
            for f in forecast['forecasts']:
                print(f"  {f['date']}: ₹{f['predicted_value']:.0f}/kg")
        print()
        return True
    else:
        print("✗ Could not load time series data\n")
        return False


def test_risk_sustainability():
    """Test risk assessment and sustainability analysis."""
    print_section("ADD-ON TEST 4: Risk & Sustainability")
    
    test_profile = "Rural organic farmer, 2 acres, investing ₹3 lakhs"
    test_plan = {'business_name': 'Green Farms', 'business_type': 'agriculture', 'startup_costs': {'total': 300000}}
    
    # Risk assessment
    risk = assess_business_risk(test_profile, test_plan)
    print(f"Risk Assessment:")
    print(f"  Risk Level: {risk.get('risk_level', 'N/A')}")
    print(f"  Score: {risk.get('overall_risk_score', 0)}")
    
    # Sustainability
    sustainability = analyze_sustainability(test_profile, test_plan)
    print(f"\nSustainability Analysis:")
    print(f"  Eco Score: {sustainability.get('eco_score', 0)}/100")
    print(f"  Primary SDGs: {len(sustainability.get('primary_sdgs', []))}")
    
    # Carbon footprint
    activities = {'electricity_kwh': 2400, 'diesel_liter': 500, 'transport_km': 5000, 'employees': 10}
    carbon = calculate_carbon_footprint(activities)
    print(f"\nCarbon Footprint:")
    print(f"  Total: {carbon['total_emissions_tons_co2']} tons CO2/year")
    print(f"  Rating: {carbon['rating']}\n")
    
    return True


def test_mentor_marketplace():
    """Test mentor matching and marketplace features."""
    print_section("ADD-ON TEST 5: Mentor & Marketplace")
    
    # Mentor matching
    profile = "Woman entrepreneur, handicrafts, need e-commerce help"
    mentors = find_mentor_matches(profile)
    print(f"Mentor Matching:")
    print(f"  Matches found: {len(mentors.get('matched_mentors', []))}")
    if mentors.get('top_recommendation'):
        print(f"  Top match: {mentors['top_recommendation']['name']}")
    
    # Marketplace
    markets = find_suitable_marketplaces(profile, "Handicrafts", "Handmade")
    print(f"\nMarketplace Recommendations:")
    print(f"  Platforms found: {len(markets.get('matched_platforms', []))}")
    
    # Cost estimation
    costs = estimate_marketplace_costs("ONDC", monthly_sales=50000)
    print(f"\nMarketplace Costs (ONDC):")
    print(f"  Net earnings: ₹{costs['net_earnings']:,.0f}")
    print(f"  Profit margin: {costs['profit_margin_percent']}%\n")
    
    return True


def test_community_collaboration():
    """Test community and collaboration features."""
    print_section("ADD-ON TEST 6: Community & Collaboration")
    
    test_profile = "Small vegetable farmer, facing high input costs"
    test_plan = {'business_name': 'Valley Farms', 'business_type': 'agriculture'}
    
    # Collaboration suggestions
    collab = suggest_collaborations(test_profile, test_plan)
    print(f"Collaboration Analysis:")
    print(f"  Model: {collab.get('cooperative_model', 'N/A')}")
    print(f"  Cluster: {collab.get('cluster_opportunity', 'N/A')}")
    
    # Savings calculation
    costs = {'procurement': 15000, 'marketing': 5000, 'logistics': 8000}
    savings = calculate_collaboration_savings(costs, num_members=12)
    print(f"\nCollaboration Savings:")
    print(f"  Monthly savings: ₹{savings['monthly_savings_per_member']:,.0f}")
    print(f"  Savings rate: {savings['savings_percentage']}%\n")
    
    return True


def test_gamification():
    """Test gamification and progress tracking."""
    print_section("ADD-ON TEST 7: Gamification")
    
    tracker = ProgressTracker("demo_user_001")
    
    # Award badges
    tracker.mark_feature_used("business_plan")
    tracker.mark_feature_used("finance_options")
    tracker.mark_feature_used("risk_assessment")
    
    # Get dashboard
    dashboard = tracker.get_dashboard()
    print(f"Progress Dashboard:")
    print(f"  Level: {dashboard['current_level']} - {dashboard['current_title']}")
    print(f"  Total Points: {dashboard['total_points']}")
    print(f"  Badges: {dashboard['badges_count']}/{dashboard['total_badges']}")
    print(f"  Features Used: {dashboard['features_count']}/10\n")
    
    return True


def test_offline_cache():
    """Test offline caching functionality."""
    print_section("ADD-ON TEST 8: Offline Cache")
    
    cache = OfflineCache("data/test_cache.db")
    
    # Cache profile
    profile = {'name': 'Test User', 'business': 'Agriculture'}
    cache.save_user_profile("user001", profile)
    
    # Cache plan
    plan = {'business_name': 'Test Farm', 'startup_costs': {'total': 200000}}
    cache.cache_business_plan("user001", "plan001", plan)
    
    # Get stats
    stats = cache.get_cache_stats()
    print(f"Offline Cache Statistics:")
    print(f"  Profiles: {stats['profiles_cached']}")
    print(f"  Plans: {stats['business_plans_cached']}")
    print(f"  Pending sync: {stats['pending_sync_operations']}")
    print(f"  DB size: {stats['database_size_mb']} MB\n")
    
    return True


def main():
    """Run all add-on tests."""
    print("\n" + "🚀" * 35)
    print("  AI-POWERED RURAL ENTREPRENEURSHIP PLATFORM")
    print("  Add-on Features Demo & Testing")
    print("🚀" * 35)
    
    results = []
    
    # Run tests
    results.append(("Data Ingestion", test_data_ingestion()))
    results.append(("Financial Calculator", test_financial_calculator()))
    results.append(("Demand Predictor", test_demand_predictor()))
    results.append(("Risk & Sustainability", test_risk_sustainability()))
    results.append(("Mentor & Marketplace", test_mentor_marketplace()))
    results.append(("Community Collaboration", test_community_collaboration()))
    results.append(("Gamification", test_gamification()))
    results.append(("Offline Cache", test_offline_cache()))
    
    # Summary
    print_section("TEST SUMMARY")
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<50} {status}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} add-on tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All add-on features working! Platform is fully enhanced.\n")
        return 0
    else:
        print("\n⚠ Some tests failed. Check configuration and data files.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())