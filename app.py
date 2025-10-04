#app.py
"""
Streamlit app for AI-Powered Rural Entrepreneurship Platform - Enhanced Edition.
Main user interface with 10 advanced features integrated.
"""

import warnings
import os
os.environ['PYTHONWARNINGS'] = 'ignore::RuntimeWarning'
warnings.filterwarnings('ignore', category=RuntimeWarning)

import streamlit as st
import json
from typing import Optional

# Import custom modules - Core
from speech_utils import transcribe_audio, synthesize_speech
from ai_pipeline_core import generate_business_plan, generate_marketing_content, find_finance_options
from vectorstore import ingest_schemes, ingest_mentors, ingest_marketplace_templates
from utils import (
    get_language_code, get_sarvam_language_code, format_currency,
    normalize_text, safe_get
)

# Import custom modules - Add-ons
from ai_pipeline_addons import assess_business_risk, analyze_sustainability, find_mentor_matches, suggest_collaborations
from finance_calculator import calculate_breakeven, calculate_roi, calculate_loan_emi, simulate_cash_flow
from demand_predictor import DemandPredictor
from community import calculate_collaboration_savings, analyze_cluster_potential
from sustainability import calculate_carbon_footprint
from mentor_matcher import match_mentors, generate_mentor_outreach_template
from marketplace import find_suitable_marketplaces, create_onboarding_checklist, estimate_marketplace_costs
from risk_assessor import assess_comprehensive_risk, calculate_risk_adjusted_returns
from gamification import ProgressTracker
from offline_sync import OfflineCache

# Page configuration
st.set_page_config(
    page_title="Rural Entrepreneurship Platform - Enhanced",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "user_profile" not in st.session_state:
    st.session_state.user_profile = ""
if "business_plan" not in st.session_state:
    st.session_state.business_plan = None
if "marketing_content" not in st.session_state:
    st.session_state.marketing_content = None
if "finance_options" not in st.session_state:
    st.session_state.finance_options = None
if "schemes_ingested" not in st.session_state:
    st.session_state.schemes_ingested = False
if "user_id" not in st.session_state:
    st.session_state.user_id = "user_001"  # Default user
if "progress_tracker" not in st.session_state:
    st.session_state.progress_tracker = ProgressTracker(st.session_state.user_id)


def ensure_data_loaded():
    """Ensure all data sources are loaded into vector database."""
    if not st.session_state.schemes_ingested:
        try:
            with st.spinner("Loading databases..."):
                if os.path.exists("data/schemes.json"):
                    ingest_schemes()
                if os.path.exists("data/mentors.json"):
                    ingest_mentors()
                if os.path.exists("data/marketplace_templates.json"):
                    ingest_marketplace_templates()
                st.session_state.schemes_ingested = True
                st.success("✓ All databases loaded successfully!")
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")


def create_download_button(content: str, filename: str, label: str):
    """Create a download button for text content."""
    st.download_button(
        label=label,
        data=content,
        file_name=filename,
        mime="text/plain"
    )


def render_sidebar():
    """Render sidebar with settings and progress."""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Language selection
        language = st.selectbox(
            "Select Language",
            options=["English", "Hindi", "Tamil", "Telugu", "Marathi", "Bengali"],
            index=0
        )
        language_code = get_language_code(language)
        
        st.divider()
        
        # Progress tracker
        st.header("🏆 Your Progress")
        dashboard = st.session_state.progress_tracker.get_dashboard()
        
        st.metric("Level", f"{dashboard['current_level']} - {dashboard['current_title']}")
        st.metric("Total Points", dashboard['total_points'])
        
        # Progress bar
        if dashboard.get('next_milestone'):
            st.progress(dashboard['progress_percent'] / 100)
            st.caption(f"{dashboard['points_to_next_level']} points to Level {dashboard['next_milestone']['level']}")
        
        st.caption(f"Badges: {dashboard['badges_count']}/{dashboard['total_badges']}")
        st.caption(f"Features: {dashboard['features_count']}/10")
        
        st.divider()
        
        # Admin
        st.header("🔧 Admin")
        if st.button("Reload Databases"):
            st.session_state.schemes_ingested = False
            ensure_data_loaded()
        
        st.divider()
        
        # Info
        st.markdown("### About")
        st.markdown("""
        **Enhanced Platform v2.0**
        
        10 Advanced Features:
        - 💹 Financial Calculator
        - 📊 Demand Predictor
        - 🛡️ Risk Assessment
        - 🌱 Sustainability Advisor
        - 🤝 Mentor Matching
        - 🏪 Marketplace Connector
        - 👥 Collaboration Tools
        - 🏆 Gamification
        - 💾 Offline Mode
        - 🎙️ Voice Mentor
        """)
        
        return language_code


def render_profile_input(language_code: str):
    """Render profile input section."""
    st.header("👤 Your Entrepreneurship Profile")
    
    input_tab1, input_tab2 = st.tabs(["✍️ Text Input", "🎤 Voice Input"])
    
    with input_tab1:
        user_input = st.text_area(
            "Describe your business idea, background, skills, and budget:",
            value=st.session_state.user_profile,
            height=150,
            placeholder="Example: I am a 35-year-old farmer with 5 acres of land. I want to start organic vegetable farming and need ₹2 lakhs for drip irrigation and seeds...",
            help="Provide details about yourself, your business idea, budget, location, and skills"
        )
        
        if st.button("💾 Save Profile", type="primary"):
            st.session_state.user_profile = normalize_text(user_input)
            st.success("Profile saved!")
    
    with input_tab2:
        st.info("🎤 Voice input feature (using Sarvam AI)")
        
        audio_file = st.file_uploader(
            "Upload audio file (WAV, MP3, OGG)",
            type=["wav", "mp3", "m4a", "ogg"],
            help="Record and upload your business idea description"
        )
        
        if audio_file:
            st.audio(audio_file)
            
            if st.button("🔄 Transcribe Audio"):
                with st.spinner("Transcribing audio..."):
                    audio_bytes = audio_file.read()
                    sarvam_lang = get_sarvam_language_code(language_code)
                    transcript = transcribe_audio(audio_bytes, language=sarvam_lang)
                    
                    if transcript:
                        st.session_state.user_profile = normalize_text(transcript)
                        st.success("✓ Audio transcribed successfully!")
                        st.text_area("Transcribed text:", value=transcript, height=100)
                    else:
                        st.error("Failed to transcribe audio. Please try again.")


def render_core_features(language_code: str):
    """Render core AI features section."""
    st.header("🚀 Core AI Services")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📋 Generate Business Plan", use_container_width=True, type="primary"):
            with st.spinner("Creating your business plan..."):
                try:
                    plan = generate_business_plan(st.session_state.user_profile)
                    st.session_state.business_plan = plan
                    st.session_state.progress_tracker.mark_feature_used("business_plan")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with col2:
        if st.button("💰 Find Financing Options", use_container_width=True, type="primary"):
            with st.spinner("Searching for relevant schemes..."):
                try:
                    finance = find_finance_options(st.session_state.user_profile)
                    st.session_state.finance_options = finance
                    st.session_state.progress_tracker.mark_feature_used("finance_options")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with col3:
        if st.button("📱 Generate Marketing Content", use_container_width=True, type="primary"):
            with st.spinner("Creating marketing content..."):
                try:
                    marketing = generate_marketing_content(st.session_state.user_profile, language_code)
                    st.session_state.marketing_content = marketing
                    st.session_state.progress_tracker.mark_feature_used("marketing_content")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")


def render_business_plan():
    """Render business plan results."""
    if st.session_state.business_plan:
        with st.expander("📋 **Business Plan**", expanded=True):
            plan = st.session_state.business_plan
            
            if "error" not in plan:
                st.subheader(safe_get(plan, "business_name", "Your Business"))
                st.markdown(f"**Type:** {safe_get(plan, 'business_type')}")
                st.markdown(f"**Summary:** {safe_get(plan, 'executive_summary')}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 💰 Financial Overview")
                    if "startup_costs" in plan and isinstance(plan["startup_costs"], dict):
                        costs = plan["startup_costs"]
                        st.metric("Total Startup Cost", format_currency(costs.get("total", 0)))
                        for key, value in costs.items():
                            if key != "total" and isinstance(value, (int, float)):
                                st.text(f"{key.replace('_', ' ').title()}: {format_currency(int(value))}")
                    
                    if "monthly_projections" in plan and isinstance(plan["monthly_projections"], dict):
                        st.markdown("### 📈 Monthly Projections")
                        proj = plan["monthly_projections"]
                        st.metric("Revenue", format_currency(proj.get("revenue", 0)))
                        st.metric("Expenses", format_currency(proj.get("expenses", 0)))
                        st.metric("Profit", format_currency(proj.get("profit", 0)))
                
                with col2:
                    st.markdown("### 🎯 Target Market")
                    st.write(safe_get(plan, "target_market"))
                    
                    st.markdown("### 📦 Products/Services")
                    products = plan.get("products_services", [])
                    if products:
                        for p in products:
                            st.write(f"• {p}")
                
                st.markdown("### 📝 Implementation Steps")
                steps = plan.get("implementation_steps", [])
                if steps:
                    for i, step in enumerate(steps, 1):
                        st.write(f"{i}. {step}")
                
                plan_text = json.dumps(plan, indent=2, ensure_ascii=False)
                create_download_button(plan_text, "business_plan.json", "📥 Download Business Plan")
            else:
                st.error(f"Error: {plan.get('error')}")


def render_finance_options():
    """Render finance options results."""
    if st.session_state.finance_options:
        with st.expander("💰 **Financing Options**", expanded=True):
            finance = st.session_state.finance_options
            
            if finance.get("matched_schemes"):
                st.subheader("🎯 Matched Schemes")
                
                for i, scheme in enumerate(finance["matched_schemes"], 1):
                    st.markdown(f"### {i}. {scheme['title']}")
                    st.write(scheme.get('description', ''))
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Min Budget", format_currency(scheme.get('min_budget', 0)))
                    with col2:
                        st.metric("Max Budget", format_currency(scheme.get('max_budget', 0)))
                    with col3:
                        relevance = scheme.get('relevance_score', 0)
                        st.metric("Match Score", f"{relevance:.0%}")
                    
                    st.markdown(f"**Target:** {scheme.get('target_audience', 'N/A')}")
                    st.markdown(f"🔗 [Learn More]({scheme.get('link', '#')})")
                    st.divider()
                
                if "analysis" in finance and isinstance(finance["analysis"], dict):
                    analysis = finance["analysis"]
                    if "error" not in analysis:
                        st.subheader("💡 Recommendations")
                        st.info(safe_get(analysis, "top_recommendation"))
                        
                        if "application_tips" in analysis:
                            st.markdown("### 📋 Application Tips")
                            for tip in analysis["application_tips"]:
                                st.write(f"✓ {tip}")
                
                finance_text = json.dumps(finance, indent=2, ensure_ascii=False)
                create_download_button(finance_text, "finance_options.json", "📥 Download Finance Info")
            else:
                st.warning("No matching schemes found for your profile.")


def render_marketing_content(language_code: str):
    """Render marketing content results."""
    if st.session_state.marketing_content:
        with st.expander("📱 **Marketing Content**", expanded=True):
            marketing = st.session_state.marketing_content
            
            if "error" not in marketing:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📄 Flyer Text")
                    flyer_text = marketing.get("flyer", "")
                    st.info(flyer_text)
                
                with col2:
                    st.subheader("💬 WhatsApp Message")
                    wa_text = marketing.get("whatsapp_message", "")
                    st.success(wa_text)
                    st.code(wa_text, language=None)
                
                marketing_text = f"FLYER:\n{flyer_text}\n\nWHATSAPP MESSAGE:\n{wa_text}"
                create_download_button(marketing_text, "marketing_content.txt", "📥 Download Marketing Content")
            else:
                st.error(f"Error: {marketing.get('error')}")


def render_advanced_features():
    """Render advanced features in tabs."""
    st.header("🎯 Advanced Features")
    
    tabs = st.tabs([
        "💹 Financial Calculator",
        "📊 Demand Predictor",
        "🛡️ Risk Assessment",
        "🌱 Sustainability",
        "🤝 Mentor Matching",
        "🏪 Marketplace",
        "👥 Collaboration",
        "🏆 Progress"
    ])
    
    # Tab 1: Financial Calculator
    with tabs[0]:
        render_financial_calculator()
    
    # Tab 2: Demand Predictor
    with tabs[1]:
        render_demand_predictor()
    
    # Tab 3: Risk Assessment
    with tabs[2]:
        render_risk_assessment()
    
    # Tab 4: Sustainability
    with tabs[3]:
        render_sustainability()
    
    # Tab 5: Mentor Matching
    with tabs[4]:
        render_mentor_matching()
    
    # Tab 6: Marketplace
    with tabs[5]:
        render_marketplace()
    
    # Tab 7: Collaboration
    with tabs[6]:
        render_collaboration()
    
    # Tab 7: Progress
    with tabs[7]:
        render_progress_dashboard()


def render_financial_calculator():
    """Render financial calculator features."""
    st.subheader("💹 Financial Planning Tools")
    
    calc_type = st.selectbox("Select Calculator", [
        "Break-Even Analysis",
        "ROI Calculator",
        "Loan EMI Calculator",
        "Cash Flow Simulation"
    ])
    
    if calc_type == "Break-Even Analysis":
        col1, col2 = st.columns(2)
        with col1:
            fixed_costs = st.number_input("Fixed Costs (₹/month)", min_value=0, value=50000, step=5000)
            variable_cost = st.number_input("Variable Cost per Unit (₹)", min_value=0, value=20, step=1)
        with col2:
            selling_price = st.number_input("Selling Price per Unit (₹)", min_value=0, value=35, step=1)
        
        if st.button("Calculate Break-Even"):
            result = calculate_breakeven(fixed_costs, variable_cost, selling_price)
            if "error" not in result:
                st.metric("Break-Even Units", f"{result['breakeven_units']:.0f}")
                st.metric("Break-Even Revenue", format_currency(int(result['breakeven_revenue'])))
                st.info(result['recommendation'])
                st.session_state.progress_tracker.mark_feature_used("financial_calculator")
            else:
                st.error(result['error'])
    
    elif calc_type == "ROI Calculator":
        col1, col2 = st.columns(2)
        with col1:
            investment = st.number_input("Initial Investment (₹)", min_value=0, value=300000, step=10000)
        with col2:
            monthly_profit = st.number_input("Monthly Profit (₹)", min_value=0, value=25000, step=1000)
        
        if st.button("Calculate ROI"):
            result = calculate_roi(investment, monthly_profit, 12)
            if "error" not in result:
                col1, col2, col3 = st.columns(3)
                col1.metric("ROI", f"{result['roi']}%")
                col2.metric("Payback Period", f"{result['payback_period_years']:.1f} years")
                col3.metric("Rating", result['rating'])
                st.info(result['recommendation'])
                st.session_state.progress_tracker.mark_feature_used("financial_calculator")
            else:
                st.error(result.get('message', 'Error calculating ROI'))
    
    elif calc_type == "Loan EMI Calculator":
        col1, col2, col3 = st.columns(3)
        with col1:
            principal = st.number_input("Loan Amount (₹)", min_value=0, value=400000, step=10000)
        with col2:
            interest = st.number_input("Interest Rate (%/year)", min_value=0.0, value=10.5, step=0.5)
        with col3:
            tenure = st.number_input("Tenure (months)", min_value=1, value=36, step=6)
        
        if st.button("Calculate EMI"):
            result = calculate_loan_emi(principal, interest, tenure)
            if "error" not in result:
                col1, col2 = st.columns(2)
                col1.metric("Monthly EMI", format_currency(int(result['emi'])))
                col2.metric("Total Interest", format_currency(int(result['total_interest'])))
                st.info(result['recommendation'])
                st.session_state.progress_tracker.mark_feature_used("financial_calculator")
            else:
                st.error(result['error'])


def render_demand_predictor():
    """Render demand prediction features."""
    st.subheader("📊 Demand & Price Forecasting")
    
    if st.button("Load Sample Data & Train Model"):
        with st.spinner("Training ML model..."):
            try:
                predictor = DemandPredictor()
                if predictor.load_data():
                    result = predictor.train_model('Tomato', 'price_per_kg')
                    st.success(f"✓ Model trained: {result['best_model']}")
                    
                    forecast = predictor.forecast_next_months('Tomato', 3, 'price_per_kg')
                    st.subheader("3-Month Price Forecast")
                    
                    for f in forecast.get('forecasts', []):
                        col1, col2, col3 = st.columns(3)
                        col1.write(f"**{f['date']}**")
                        col2.write(f"₹{f['predicted_value']:.0f}/kg")
                        col3.write(f"Season: {f['season']}")
                    
                    st.info(forecast.get('recommendation', ''))
                    st.session_state.progress_tracker.mark_feature_used("demand_prediction")
                else:
                    st.error("Could not load time series data")
            except Exception as e:
                st.error(f"Error: {str(e)}")


def render_risk_assessment():
    """Render risk assessment features."""
    st.subheader("🛡️ Business Risk Analysis")
    
    if st.session_state.business_plan and st.button("Assess Risks"):
        with st.spinner("Analyzing risks..."):
            try:
                risk = assess_comprehensive_risk(st.session_state.user_profile, st.session_state.business_plan)
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Risk Level", risk.get('risk_level', 'N/A'))
                col2.metric("Risk Score", f"{risk.get('overall_risk_score', 0):.2f}")
                col3.metric("Confidence", risk.get('confidence', 'N/A'))
                
                if risk.get('top_5_risks'):
                    st.subheader("Top 5 Risks")
                    for r in risk['top_5_risks']:
                        with st.expander(f"{r['rank']}. {r['risk']} ({r['severity']})"):
                            st.write(f"**Category:** {r['category']}")
                            st.write(f"**Likelihood:** {r['likelihood']}")
                            st.write(f"**Priority Score:** {r['priority_score']:.2f}")
                
                st.session_state.progress_tracker.mark_feature_used("risk_assessment")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.info("Generate a business plan first to assess risks.")


def render_sustainability():
    """Render sustainability features."""
    st.subheader("🌱 Sustainability & SDG Analysis")
    
    if st.session_state.business_plan and st.button("Analyze Sustainability"):
        with st.spinner("Analyzing sustainability..."):
            try:
                sustainability = analyze_sustainability(st.session_state.user_profile, st.session_state.business_plan)
                
                st.metric("Eco Score", f"{sustainability.get('eco_score', 0)}/100")
                
                if sustainability.get('primary_sdgs'):
                    st.subheader("Primary SDG Alignment")
                    for sdg in sustainability['primary_sdgs']:
                        with st.expander(f"SDG {sdg['sdg_number']}: {sdg['sdg_name']}"):
                            st.write(f"**Alignment:** {sdg['alignment_score']*100:.0f}%")
                            st.write(f"**Impact:** {sdg['impact_pathway']}")
                
                if sustainability.get('eco_recommendations'):
                    st.subheader("Eco-Friendly Recommendations")
                    for rec in sustainability['eco_recommendations'][:3]:
                        st.success(rec)
                
                st.session_state.progress_tracker.mark_feature_used("sustainability")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.info("Generate a business plan first to analyze sustainability.")


def render_mentor_matching():
    """Render mentor matching features."""
    st.subheader("🤝 Find Your Mentor")
    
    if st.button("Find Mentors"):
        with st.spinner("Matching mentors..."):
            try:
                mentors = find_mentor_matches(st.session_state.user_profile)
                
                if mentors.get('matched_mentors'):
                    st.success(f"Found {len(mentors['matched_mentors'])} mentors!")
                    
                    for i, mentor in enumerate(mentors['matched_mentors'][:3], 1):
                        with st.expander(f"{i}. {mentor['name']} - {mentor['location']}"):
                            st.write(f"**Experience:** {mentor['experience_years']} years")
                            st.write(f"**Languages:** {', '.join(mentor['languages'])}")
                            st.write(f"**Availability:** {mentor['availability']}")
                            st.write(f"**Match Score:** {mentor.get('match_score', 0):.0%}")
                            st.write(f"**Contact:** {mentor['contact_preference']}")
                    
                    st.session_state.progress_tracker.mark_feature_used("mentor_matching")
                else:
                    st.warning("No mentors found. Ensure mentor database is loaded.")
            except Exception as e:
                st.error(f"Error: {str(e)}")


def render_marketplace():
    """Render marketplace connector features."""
    st.subheader("🏪 E-Commerce Marketplace Integration")
    
    business_type = st.text_input("Business Type", "Handicrafts")
    product_category = st.text_input("Product Category", "Handmade")
    
    if st.button("Find Marketplaces"):
        with st.spinner("Finding suitable platforms..."):
            try:
                markets = find_suitable_marketplaces(st.session_state.user_profile, business_type, product_category)
                
                if markets.get('recommendations'):
                    rec = markets['recommendations']
                    if rec.get('primary_platform'):
                        primary = rec['primary_platform']
                        st.success(f"**Recommended:** {primary['name']}")
                        st.write(f"**Why:** {primary.get('why_recommended', 'Good fit')}")
                        st.metric("Suitability", f"{primary.get('suitability_score', 0)*100:.0f}%")
                        st.write(f"**Commission:** {primary.get('commission_rate', 'Variable')}")
                        
                        # Cost estimation
                        monthly_sales = st.number_input("Expected Monthly Sales (₹)", value=50000, step=5000)
                        costs = estimate_marketplace_costs(primary['name'], monthly_sales)
                        
                        col1, col2 = st.columns(2)
                        col1.metric("Net Earnings", format_currency(int(costs['net_earnings'])))
                        col2.metric("Profit Margin", f"{costs['profit_margin_percent']}%")
                
                st.session_state.progress_tracker.mark_feature_used("marketplace")
            except Exception as e:
                st.error(f"Error: {str(e)}")


def render_collaboration():
    """Render collaboration features."""
    st.subheader("👥 Collaboration Opportunities")
    
    if st.session_state.business_plan and st.button("Analyze Collaboration"):
        with st.spinner("Finding collaboration opportunities..."):
            try:
                collab = suggest_collaborations(st.session_state.user_profile, st.session_state.business_plan)
                
                st.write(f"**Model:** {collab.get('cooperative_model', 'N/A')}")
                st.write(f"**Cluster:** {collab.get('cluster_opportunity', 'N/A')}")
                
                if collab.get('collaboration_benefits'):
                    st.subheader("Benefits")
                    for benefit in collab['collaboration_benefits']:
                        st.success(benefit)
                
                # Savings calculator
                st.subheader("Calculate Potential Savings")
                col1, col2 = st.columns(2)
                with col1:
                    procurement = st.number_input("Procurement Cost (₹/month)", value=15000)
                    marketing = st.number_input("Marketing Cost (₹/month)", value=5000)
                with col2:
                    logistics = st.number_input("Logistics Cost (₹/month)", value=8000)
                    members = st.number_input("Cooperative Members", value=12, min_value=2)
                
                if st.button("Calculate Savings"):
                    costs = {'procurement': procurement, 'marketing': marketing, 'logistics': logistics}
                    savings = calculate_collaboration_savings(costs, members)
                    
                    col1, col2 = st.columns(2)
                    col1.metric("Monthly Savings", format_currency(int(savings['monthly_savings_per_member'])))
                    col2.metric("Savings Rate", f"{savings['savings_percentage']}%")
                    st.info(savings['recommendation'])
                
                st.session_state.progress_tracker.mark_feature_used("collaboration")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.info("Generate a business plan first to analyze collaboration opportunities.")


def render_progress_dashboard():
    """Render gamification progress dashboard."""
    st.subheader("🏆 Your Entrepreneurship Journey")
    
    dashboard = st.session_state.progress_tracker.get_dashboard()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Level", dashboard['current_level'])
    col2.metric("Total Points", dashboard['total_points'])
    col3.metric("Badges", f"{dashboard['badges_count']}/{dashboard['total_badges']}")
    
    # Progress to next level
    if dashboard.get('next_milestone'):
        st.subheader("Next Milestone")
        st.progress(dashboard['progress_percent'] / 100)
        st.write(f"**{dashboard['next_milestone']['title']}** - {dashboard['points_to_next_level']} points needed")
    
    # Earned badges
    if dashboard.get('badges_earned'):
        st.subheader("Earned Badges")
        cols = st.columns(min(5, len(dashboard['badges_earned'])))
        for i, badge in enumerate(dashboard['badges_earned'][:5]):
            with cols[i]:
                st.write(f"{badge['icon']}")
                st.caption(badge['name'])
    
    # Recommendations
    if dashboard.get('recommendations'):
        st.subheader("Recommended Actions")
        for rec in dashboard['recommendations']:
            st.info(rec)


def main():
    """Main application function."""
    st.title("🌾 AI-Powered Rural Entrepreneurship Platform")
    st.markdown("*Enhanced Edition v2.0 - Empowering rural entrepreneurs with AI-driven insights*")
    
    # Render sidebar
    language_code = render_sidebar()
    
    # Ensure data loaded
    ensure_data_loaded()
    
    # Profile input section
    render_profile_input(language_code)
    
    # Check if profile exists
    if not st.session_state.user_profile:
        st.warning("⚠️ Please enter your entrepreneurship profile above to get started.")
        return
    
    st.divider()
    
    # Core features
    render_core_features(language_code)
    
    st.divider()
    
    # Display core results
    st.header("📊 Core Results")
    render_business_plan()
    render_finance_options()
    render_marketing_content(language_code)
    
    st.divider()
    
    # Advanced features
    render_advanced_features()


if __name__ == "__main__":
    main()