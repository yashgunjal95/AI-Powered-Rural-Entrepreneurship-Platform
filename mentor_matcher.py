#mentor_matcher.py
"""
Mentor matching module using RAG to find and rank mentors based on entrepreneur needs.
Implements scoring algorithm and engagement recommendations.
"""

import json
from typing import Dict, Any, List, Optional
from vectorstore import search_mentors
from groq_client import call_llm, call_llm_json


def match_mentors(
    user_profile_text: str,
    expertise_needed: Optional[List[str]] = None,
    preferred_language: Optional[str] = None,
    location_preference: Optional[str] = None
) -> Dict[str, Any]:
    """
    Match entrepreneurs with suitable mentors using RAG and scoring.
    
    Args:
        user_profile_text: Entrepreneur profile and needs
        expertise_needed: List of expertise areas needed
        preferred_language: Preferred communication language
        location_preference: Preferred mentor location
    
    Returns:
        Dictionary with matched mentors and recommendations
    """
    # Enhance query with preferences
    enhanced_query = user_profile_text
    if expertise_needed:
        enhanced_query += f" Need expertise in: {', '.join(expertise_needed)}."
    if preferred_language:
        enhanced_query += f" Preferred language: {preferred_language}."
    if location_preference:
        enhanced_query += f" Location: {location_preference}."
    
    # Search mentor database
    matched_mentors = search_mentors(enhanced_query, k=5)
    
    if not matched_mentors:
        return {
            "matched_mentors": [],
            "error": "No mentors found. Ensure mentor database is loaded.",
            "recommendation": "Please try broadening your search criteria."
        }
    
    # Calculate enhanced scores
    for mentor in matched_mentors:
        mentor['final_score'] = calculate_mentor_score(
            mentor,
            expertise_needed,
            preferred_language,
            location_preference
        )
    
    # Sort by final score
    matched_mentors.sort(key=lambda x: x['final_score'], reverse=True)
    
    # Get LLM analysis for top 3 mentors
    top_mentors = matched_mentors[:3]
    mentors_context = "\n\n".join([
        f"Mentor {i+1}: {m['name']}\n"
        f"Location: {m['location']}\n"
        f"Experience: {m['experience_years']} years\n"
        f"Languages: {', '.join(m['languages'])}\n"
        f"Availability: {m['availability']}\n"
        f"Contact: {m['contact_preference']}\n"
        f"Match Score: {m['final_score']:.0%}\n"
        f"Profile: {m['profile']}"
        for i, m in enumerate(top_mentors)
    ])
    
    system_prompt = """You are a mentorship coordinator expert in matching rural entrepreneurs with mentors.
Provide specific, actionable engagement recommendations."""
    
    prompt = f"""Analyze these mentor matches for the entrepreneur:

ENTREPRENEUR NEEDS:
{user_profile_text}

TOP MATCHED MENTORS:
{mentors_context}

Provide mentorship plan in JSON format:
{{
  "best_match": {{
    "mentor_name": "Name of top mentor",
    "key_strengths": ["Strength 1", "Strength 2", "Strength 3"],
    "why_best_fit": "Specific reasons this mentor is ideal",
    "potential_challenges": "Any potential mismatches or challenges"
  }},
  "engagement_roadmap": [
    {{
      "phase": "Initial Connection",
      "timeline": "Week 1-2",
      "activities": ["Schedule 30-min introductory call", "Share business plan", "Discuss expectations"]
    }},
    {{
      "phase": "Goal Setting",
      "timeline": "Week 3-4",
      "activities": ["Define 3-month objectives", "Establish meeting cadence", "Set success metrics"]
    }},
    {{
      "phase": "Active Mentorship",
      "timeline": "Month 2-6",
      "activities": ["Bi-weekly check-ins", "Problem-solving sessions", "Network introductions"]
    }}
  ],
  "learning_objectives": [
    "Master financial planning and cash flow management",
    "Build market linkages and distribution channels",
    "Develop leadership and team management skills"
  ],
  "expected_outcomes": "Concrete, measurable outcomes from mentorship relationship",
  "success_metrics": ["Metric 1", "Metric 2", "Metric 3"],
  "backup_mentors": [
    {{"name": "Mentor 2 name", "when_to_contact": "If primary mentor unavailable"}},
    {{"name": "Mentor 3 name", "when_to_contact": "For specialized expertise"}}
  ],
  "first_message_template": "Draft message to send to mentor for initial outreach"
}}

Be specific and practical for rural India context."""
    
    analysis = call_llm_json(prompt, system_prompt=system_prompt, max_tokens=1200)
    
    return {
        "matched_mentors": matched_mentors[:5],
        "top_recommendation": top_mentors[0] if top_mentors else None,
        "mentorship_plan": analysis,
        "total_matches": len(matched_mentors)
    }


def calculate_mentor_score(
    mentor: Dict[str, Any],
    expertise_needed: Optional[List[str]],
    preferred_language: Optional[str],
    location_preference: Optional[str]
) -> float:
    """
    Calculate comprehensive mentor match score.
    
    Args:
        mentor: Mentor data dictionary
        expertise_needed: List of required expertise
        preferred_language: Preferred language
        location_preference: Preferred location
    
    Returns:
        Score between 0 and 1
    """
    score = mentor.get('match_score', 0.5)  # Base RAG score
    
    # Bonus for language match (up to +0.1)
    if preferred_language:
        mentor_languages = [lang.strip().lower() for lang in mentor.get('languages', [])]
        if preferred_language.lower() in mentor_languages:
            score += 0.1
    
    # Bonus for location proximity (up to +0.05)
    if location_preference:
        mentor_location = mentor.get('location', '').lower()
        if location_preference.lower() in mentor_location:
            score += 0.05
    
    # Bonus for experience level (up to +0.05)
    experience = mentor.get('experience_years', 0)
    if experience >= 15:
        score += 0.05
    elif experience >= 10:
        score += 0.03
    
    # Bonus for availability (up to +0.05)
    availability = mentor.get('availability', '').lower()
    if 'flexible' in availability:
        score += 0.05
    elif 'weekends' in availability or 'weekdays' in availability:
        score += 0.03
    
    return min(score, 1.0)  # Cap at 1.0


def generate_mentor_outreach_template(
    mentor_name: str,
    entrepreneur_name: str,
    business_brief: str,
    specific_help_needed: str
) -> str:
    """
    Generate personalized outreach message template.
    
    Args:
        mentor_name: Name of mentor
        entrepreneur_name: Name of entrepreneur
        business_brief: Brief description of business
        specific_help_needed: What help is needed
    
    Returns:
        Formatted message template
    """
    template = f"""Subject: Mentorship Request - {business_brief}

Dear {mentor_name},

My name is {entrepreneur_name}, and I am a rural entrepreneur working on {business_brief}.

I came across your profile and was impressed by your experience and success stories in this field. Your expertise would be invaluable as I navigate the challenges of {specific_help_needed}.

I would be grateful for the opportunity to connect with you for mentorship guidance. I am flexible with timing and can accommodate your schedule.

Some specific areas where I could benefit from your guidance:
- {specific_help_needed}
- Building market connections
- Scaling operations sustainably

Would you be open to a brief 20-30 minute introductory call to discuss potential mentorship?

Thank you for considering my request.

Best regards,
{entrepreneur_name}

---
You can reply to this message or contact me at: [Your Phone/Email]
"""
    return template


def track_mentorship_progress(
    mentor_id: str,
    entrepreneur_id: str,
    sessions_completed: int,
    goals_achieved: List[str],
    challenges_faced: List[str]
) -> Dict[str, Any]:
    """
    Track and analyze mentorship relationship progress.
    
    Args:
        mentor_id: Mentor identifier
        entrepreneur_id: Entrepreneur identifier
        sessions_completed: Number of mentorship sessions
        goals_achieved: List of achieved goals
        challenges_faced: List of challenges
    
    Returns:
        Progress analysis dictionary
    """
    # Calculate engagement score
    expected_sessions = 6  # Bi-weekly for 3 months
    engagement_rate = min(sessions_completed / expected_sessions, 1.0)
    
    # Calculate success rate
    total_goals = len(goals_achieved) + len(challenges_faced)
    success_rate = len(goals_achieved) / total_goals if total_goals > 0 else 0
    
    # Determine health status
    if engagement_rate >= 0.8 and success_rate >= 0.6:
        status = "Excellent"
        recommendation = "Mentorship is highly effective. Continue with current approach."
    elif engagement_rate >= 0.6 and success_rate >= 0.4:
        status = "Good"
        recommendation = "Solid progress. Consider increasing session frequency for faster results."
    elif engagement_rate >= 0.4 or success_rate >= 0.3:
        status = "Moderate"
        recommendation = "Some challenges. Schedule a goal-reset session with mentor."
    else:
        status = "Needs Attention"
        recommendation = "Low engagement or success. Consider finding additional mentor or adjusting goals."
    
    return {
        "mentor_id": mentor_id,
        "entrepreneur_id": entrepreneur_id,
        "sessions_completed": sessions_completed,
        "expected_sessions": expected_sessions,
        "engagement_rate": round(engagement_rate * 100, 1),
        "goals_achieved": goals_achieved,
        "goals_count": len(goals_achieved),
        "challenges_faced": challenges_faced,
        "success_rate": round(success_rate * 100, 1),
        "health_status": status,
        "recommendation": recommendation,
        "next_steps": [
            "Schedule next session within 2 weeks" if engagement_rate < 0.7 else "Maintain current cadence",
            "Review and update goals" if success_rate < 0.5 else "Continue with current goals",
            "Seek additional support if needed"
        ]
    }


if __name__ == "__main__":
    print("Testing Mentor Matcher Module...\n")
    
    test_profile = """
    30-year-old woman entrepreneur starting handicraft business in rural Karnataka.
    Need help with marketing, pricing strategy, and e-commerce setup.
    Looking for mentor who understands women's challenges in rural business.
    """
    
    # Test mentor matching
    print("=" * 60)
    print("TEST 1: Mentor Matching")
    print("=" * 60)
    matches = match_mentors(
        test_profile,
        expertise_needed=['handicrafts', 'e-commerce', 'women entrepreneurship'],
        preferred_language='Kannada',
        location_preference='Karnataka'
    )
    print(f"Total matches: {matches.get('total_matches', 0)}")
    if matches.get('top_recommendation'):
        print(f"Top mentor: {matches['top_recommendation']['name']}")
        print(f"Score: {matches['top_recommendation']['final_score']:.0%}")
    
    # Test outreach template
    print("\n" + "=" * 60)
    print("TEST 2: Outreach Template")
    print("=" * 60)
    template = generate_mentor_outreach_template(
        "Priya Sharma",
        "Lakshmi Devi",
        "handicraft business",
        "e-commerce and digital marketing"
    )
    print(template[:200] + "...")
    
    # Test progress tracking
    print("\n" + "=" * 60)
    print("TEST 3: Progress Tracking")
    print("=" * 60)
    progress = track_mentorship_progress(
        "MENTOR-002",
        "ENTREPRENEUR-001",
        sessions_completed=5,
        goals_achieved=["Set up online store", "Increase sales by 40%"],
        challenges_faced=["Packaging costs high"]
    )
    print(f"Health Status: {progress['health_status']}")
    print(f"Success Rate: {progress['success_rate']}%")