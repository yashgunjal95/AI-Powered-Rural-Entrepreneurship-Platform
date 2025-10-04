#demo_run.py
"""
Command-line demo script to test core AI pipeline functions without Streamlit.
Useful for debugging and unit testing individual components.
"""

import json
import sys
from vectorstore import ingest_schemes, search_schemes
from ai_pipeline import generate_business_plan, generate_marketing_content, find_finance_options
from groq_client import call_llm
from utils import format_currency


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def test_vectorstore():
    """Test vector store ingestion and search."""
    print_section("TEST 1: Vector Store Operations")
    
    # Ingest schemes
    print("📥 Ingesting schemes into ChromaDB...")
    try:
        ingest_schemes("data/schemes.json")
        print("✓ Schemes ingested successfully\n")
    except Exception as e:
        print(f"✗ Error ingesting schemes: {str(e)}\n")
        return False
    
    # Test search
    print("🔍 Testing search functionality...")
    test_query = "woman entrepreneur dairy business 2 lakh rupees"
    print(f"Query: '{test_query}'\n")
    
    try:
        results = search_schemes(test_query, k=3)
        print(f"Found {len(results)} matching schemes:\n")
        
        for i, scheme in enumerate(results, 1):
            print(f"{i}. {scheme['title']}")
            print(f"   Budget: {format_currency(scheme['min_budget'])} - {format_currency(scheme['max_budget'])}")
            print(f"   Relevance: {scheme.get('relevance_score', 0):.2%}\n")
        
        return True
    except Exception as e:
        print(f"✗ Error searching schemes: {str(e)}\n")
        return False


def test_llm():
    """Test basic LLM call."""
    print_section("TEST 2: Groq LLM Connection")
    
    test_prompt = "List 3 key skills needed for a rural entrepreneur in one sentence."
    print(f"Prompt: {test_prompt}\n")
    
    try:
        response = call_llm(
            test_prompt,
            system_prompt="You are a concise business advisor.",
            max_tokens=150
        )
        print(f"Response: {response}\n")
        
        if "[Error:" in response:
            print("⚠ LLM returned an error. Check GROQ_API_KEY in .env file\n")
            return False
        
        print("✓ LLM connection successful\n")
        return True
    except Exception as e:
        print(f"✗ Error calling LLM: {str(e)}\n")
        return False


def test_business_plan():
    """Test business plan generation."""
    print_section("TEST 3: Business Plan Generation")
    
    profile = """
    I am a 28-year-old farmer from Punjab with 3 acres of land.
    I want to start organic vegetable farming with direct-to-consumer sales.
    I have ₹1.5 lakh savings and need ₹2 lakhs more for drip irrigation,
    greenhouse setup, and initial seeds. I have 5 years farming experience.
    """
    
    print(f"Profile: {profile.strip()}\n")
    print("Generating business plan...\n")
    
    try:
        plan = generate_business_plan(profile)
        
        if "error" in plan:
            print(f"✗ Error: {plan['error']}\n")
            return False
        
        print("✓ Business Plan Generated:\n")
        print(f"Business Name: {plan.get('business_name', 'N/A')}")
        print(f"Type: {plan.get('business_type', 'N/A')}")
        print(f"Summary: {plan.get('executive_summary', 'N/A')[:100]}...")
        
        if "startup_costs" in plan:
            costs = plan["startup_costs"]
            print(f"\nStartup Costs: {format_currency(costs.get('total', 0))}")
        
        print("\n✓ Business plan generation successful\n")
        return True
    except Exception as e:
        print(f"✗ Error generating business plan: {str(e)}\n")
        return False


def test_finance_options():
    """Test finance option matching."""
    print_section("TEST 4: Finance Options Matching")
    
    profile = """
    SC/ST woman entrepreneur from rural area wanting to start a tailoring unit.
    Need ₹8 lakh for equipment and working capital.
    """
    
    print(f"Profile: {profile.strip()}\n")
    print("Finding finance options...\n")
    
    try:
        finance = find_finance_options(profile)
        
        schemes = finance.get("matched_schemes", [])
        print(f"✓ Found {len(schemes)} matching schemes:\n")
        
        for i, scheme in enumerate(schemes, 1):
            print(f"{i}. {scheme['title']}")
            print(f"   Budget Range: {format_currency(scheme['min_budget'])} - {format_currency(scheme['max_budget'])}")
        
        if "analysis" in finance:
            analysis = finance["analysis"]
            if "top_recommendation" in analysis:
                print(f"\nTop Recommendation: {analysis['top_recommendation'][:100]}...\n")
        
        print("✓ Finance matching successful\n")
        return True
    except Exception as e:
        print(f"✗ Error finding finance options: {str(e)}\n")
        return False


def test_marketing_content():
    """Test marketing content generation."""
    print_section("TEST 5: Marketing Content Generation")
    
    profile = """
    Small handicraft business selling handmade pottery.
    Target customers are urban buyers looking for traditional crafts.
    """
    
    print(f"Profile: {profile.strip()}\n")
    print("Generating marketing content...\n")
    
    try:
        marketing = generate_marketing_content(profile, language_code="en")
        
        if "error" in marketing:
            print(f"✗ Error: {marketing['error']}\n")
            return False
        
        print("✓ Marketing Content Generated:\n")
        print("FLYER:")
        print(marketing.get("flyer", "N/A"))
        print("\nWHATSAPP MESSAGE:")
        print(marketing.get("whatsapp_message", "N/A"))
        print("\n✓ Marketing content generation successful\n")
        return True
    except Exception as e:
        print(f"✗ Error generating marketing content: {str(e)}\n")
        return False


def main():
    """Run all tests."""
    print("\n" + "🌾" * 35)
    print("  AI-POWERED RURAL ENTREPRENEURSHIP PLATFORM")
    print("  Demo & Testing Script")
    print("🌾" * 35)
    
    results = []
    
    # Run tests
    results.append(("Vector Store", test_vectorstore()))
    results.append(("LLM Connection", test_llm()))
    results.append(("Business Plan", test_business_plan()))
    results.append(("Finance Options", test_finance_options()))
    results.append(("Marketing Content", test_marketing_content()))
    
    # Summary
    print_section("TEST SUMMARY")
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! Platform is ready to use.\n")
        return 0
    else:
        print("\n⚠ Some tests failed. Check configuration and API keys.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())