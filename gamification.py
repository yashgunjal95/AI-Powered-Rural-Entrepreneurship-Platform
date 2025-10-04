#gamification.py
"""
Gamification and progress tracking module.
Implements badges, milestones, and progress visualization for entrepreneur journey.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import os


# Badge definitions
BADGE_REGISTRY = {
    "first_steps": {
        "id": "first_steps",
        "name": "First Steps",
        "description": "Created your first business plan",
        "icon": "🎯",
        "points": 10,
        "category": "Getting Started"
    },
    "finance_seeker": {
        "id": "finance_seeker",
        "name": "Finance Seeker",
        "description": "Found financing options for your business",
        "icon": "💰",
        "points": 15,
        "category": "Finance"
    },
    "market_ready": {
        "id": "market_ready",
        "name": "Market Ready",
        "description": "Generated marketing content",
        "icon": "📱",
        "points": 15,
        "category": "Marketing"
    },
    "risk_aware": {
        "id": "risk_aware",
        "name": "Risk Aware",
        "description": "Completed risk assessment",
        "icon": "🛡️",
        "points": 20,
        "category": "Planning"
    },
    "eco_warrior": {
        "id": "eco_warrior",
        "name": "Eco Warrior",
        "description": "Analyzed sustainability and SDG alignment",
        "icon": "🌱",
        "points": 20,
        "category": "Sustainability"
    },
    "mentor_connected": {
        "id": "mentor_connected",
        "name": "Mentor Connected",
        "description": "Matched with a mentor",
        "icon": "🤝",
        "points": 25,
        "category": "Mentorship"
    },
    "marketplace_explorer": {
        "id": "marketplace_explorer",
        "name": "Marketplace Explorer",
        "description": "Explored e-commerce platforms",
        "icon": "🏪",
        "points": 15,
        "category": "Market Access"
    },
    "community_builder": {
        "id": "community_builder",
        "name": "Community Builder",
        "description": "Analyzed collaboration opportunities",
        "icon": "👥",
        "points": 20,
        "category": "Collaboration"
    },
    "data_driven": {
        "id": "data_driven",
        "name": "Data Driven",
        "description": "Used demand predictor for forecasting",
        "icon": "📊",
        "points": 25,
        "category": "Analytics"
    },
    "financial_planner": {
        "id": "financial_planner",
        "name": "Financial Planner",
        "description": "Calculated ROI and break-even",
        "icon": "💹",
        "points": 20,
        "category": "Finance"
    },
    "completionist": {
        "id": "completionist",
        "name": "Completionist",
        "description": "Used all 10 platform features",
        "icon": "⭐",
        "points": 100,
        "category": "Achievement"
    }
}


# Journey milestones
MILESTONES = [
    {"points": 50, "level": 1, "title": "Beginner Entrepreneur", "reward": "Basic toolkit unlocked"},
    {"points": 150, "level": 2, "title": "Aspiring Business Owner", "reward": "Advanced features unlocked"},
    {"points": 300, "level": 3, "title": "Serious Entrepreneur", "reward": "Premium insights unlocked"},
    {"points": 500, "level": 4, "title": "Business Builder", "reward": "Expert guidance unlocked"},
    {"points": 750, "level": 5, "title": "Master Entrepreneur", "reward": "All features mastered"}
]


class ProgressTracker:
    """Track entrepreneur's progress through the platform."""
    
    def __init__(self, user_id: str):
        """Initialize tracker for user."""
        self.user_id = user_id
        self.progress_file = f"data/progress_{user_id}.json"
        self.progress = self._load_progress()
    
    def _load_progress(self) -> Dict[str, Any]:
        """Load user progress from file."""
        if os.path.exists(self.progress_file):
            with open(self.progress_file, 'r') as f:
                return json.load(f)
        else:
            return {
                "user_id": self.user_id,
                "total_points": 0,
                "current_level": 0,
                "badges_earned": [],
                "features_used": [],
                "journey_start": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat(),
                "milestones_achieved": []
            }
    
    def _save_progress(self):
        """Save progress to file."""
        os.makedirs("data", exist_ok=True)
        self.progress["last_activity"] = datetime.now().isoformat()
        with open(self.progress_file, 'w') as f:
            json.dump(self.progress, f, indent=2)
    
    def award_badge(self, badge_id: str) -> Dict[str, Any]:
        """
        Award badge to user.
        
        Args:
            badge_id: Badge identifier
        
        Returns:
            Badge details and notification
        """
        if badge_id not in BADGE_REGISTRY:
            return {"error": f"Badge {badge_id} not found"}
        
        if badge_id in self.progress["badges_earned"]:
            return {"already_earned": True, "badge": BADGE_REGISTRY[badge_id]}
        
        badge = BADGE_REGISTRY[badge_id]
        self.progress["badges_earned"].append(badge_id)
        self.progress["total_points"] += badge["points"]
        
        # Check for level up
        level_up = self._check_level_up()
        
        self._save_progress()
        
        return {
            "newly_earned": True,
            "badge": badge,
            "total_points": self.progress["total_points"],
            "level_up": level_up
        }
    
    def mark_feature_used(self, feature_name: str) -> Dict[str, Any]:
        """
        Mark feature as used and award appropriate badge.
        
        Args:
            feature_name: Name of feature used
        
        Returns:
            Updated progress and any badges earned
        """
        feature_to_badge = {
            "business_plan": "first_steps",
            "finance_options": "finance_seeker",
            "marketing_content": "market_ready",
            "risk_assessment": "risk_aware",
            "sustainability": "eco_warrior",
            "mentor_matching": "mentor_connected",
            "marketplace": "marketplace_explorer",
            "collaboration": "community_builder",
            "demand_prediction": "data_driven",
            "financial_calculator": "financial_planner"
        }
        
        if feature_name not in self.progress["features_used"]:
            self.progress["features_used"].append(feature_name)
        
        # Award corresponding badge
        badge_result = None
        if feature_name in feature_to_badge:
            badge_result = self.award_badge(feature_to_badge[feature_name])
        
        # Check for completionist badge
        if len(self.progress["features_used"]) >= 10:
            completionist_result = self.award_badge("completionist")
            if completionist_result.get("newly_earned"):
                badge_result = completionist_result
        
        self._save_progress()
        
        return {
            "feature": feature_name,
            "features_used_count": len(self.progress["features_used"]),
            "badge_earned": badge_result
        }
    
    def _check_level_up(self) -> Optional[Dict[str, Any]]:
        """Check if user leveled up."""
        current_points = self.progress["total_points"]
        current_level = self.progress["current_level"]
        
        for milestone in MILESTONES:
            if current_points >= milestone["points"] and current_level < milestone["level"]:
                self.progress["current_level"] = milestone["level"]
                self.progress["milestones_achieved"].append({
                    "level": milestone["level"],
                    "achieved_at": datetime.now().isoformat()
                })
                return milestone
        
        return None
    
    def get_dashboard(self) -> Dict[str, Any]:
        """
        Get complete progress dashboard.
        
        Returns:
            Dashboard with all progress metrics
        """
        current_points = self.progress["total_points"]
        current_level = self.progress["current_level"]
        
        # Find next milestone
        next_milestone = None
        for milestone in MILESTONES:
            if current_level < milestone["level"]:
                next_milestone = milestone
                break
        
        # Calculate progress to next level
        if next_milestone:
            points_needed = next_milestone["points"] - current_points
            progress_percent = (current_points / next_milestone["points"]) * 100
        else:
            points_needed = 0
            progress_percent = 100
        
        # Get earned badges details
        earned_badges = [BADGE_REGISTRY[bid] for bid in self.progress["badges_earned"]]
        
        # Get available badges
        available_badges = [
            badge for badge_id, badge in BADGE_REGISTRY.items()
            if badge_id not in self.progress["badges_earned"]
        ]
        
        return {
            "user_id": self.user_id,
            "total_points": current_points,
            "current_level": current_level,
            "current_title": MILESTONES[current_level]["title"] if current_level < len(MILESTONES) else "Master Entrepreneur",
            "badges_earned": earned_badges,
            "badges_count": len(earned_badges),
            "total_badges": len(BADGE_REGISTRY),
            "features_used": self.progress["features_used"],
            "features_count": len(self.progress["features_used"]),
            "next_milestone": next_milestone,
            "points_to_next_level": points_needed,
            "progress_percent": round(progress_percent, 1),
            "available_badges": available_badges[:5],  # Show next 5 badges to earn
            "journey_duration_days": self._calculate_journey_days(),
            "recommendations": self._generate_recommendations()
        }
    
    def _calculate_journey_days(self) -> int:
        """Calculate days since journey started."""
        start_date = datetime.fromisoformat(self.progress["journey_start"])
        return (datetime.now() - start_date).days
    
    def _generate_recommendations(self) -> List[str]:
        """Generate personalized recommendations."""
        recommendations = []
        
        features_used = set(self.progress["features_used"])
        all_features = {"business_plan", "finance_options", "marketing_content", 
                       "risk_assessment", "sustainability", "mentor_matching",
                       "marketplace", "collaboration", "demand_prediction", "financial_calculator"}
        
        unused_features = all_features - features_used
        
        if "risk_assessment" in unused_features:
            recommendations.append("Complete risk assessment to earn 'Risk Aware' badge (20 points)")
        
        if "mentor_matching" in unused_features:
            recommendations.append("Find a mentor to earn 'Mentor Connected' badge (25 points)")
        
        if "demand_prediction" in unused_features:
            recommendations.append("Try demand predictor to earn 'Data Driven' badge (25 points)")
        
        if len(recommendations) == 0:
            recommendations.append("Great job! You're exploring all features. Keep going!")
        
        return recommendations[:3]  # Return top 3 recommendations


def generate_achievement_report(user_id: str) -> str:
    """
    Generate formatted achievement report.
    
    Args:
        user_id: User identifier
    
    Returns:
        Formatted text report
    """
    tracker = ProgressTracker(user_id)
    dashboard = tracker.get_dashboard()
    
    report = f"""
ENTREPRENEURSHIP JOURNEY REPORT
{'=' * 60}
User: {user_id}
Journey Duration: {dashboard['journey_duration_days']} days
Current Level: {dashboard['current_level']} - {dashboard['current_title']}

PROGRESS SUMMARY
{'=' * 60}
Total Points: {dashboard['total_points']}
Badges Earned: {dashboard['badges_count']}/{dashboard['total_badges']}
Features Explored: {dashboard['features_count']}/10

BADGES EARNED
{'=' * 60}
"""
    
    for badge in dashboard['badges_earned']:
        report += f"{badge['icon']} {badge['name']} - {badge['description']}\n"
    
    if dashboard['next_milestone']:
        report += f"\nNEXT MILESTONE\n{'=' * 60}\n"
        report += f"Level {dashboard['next_milestone']['level']}: {dashboard['next_milestone']['title']}\n"
        report += f"Points needed: {dashboard['points_to_next_level']}\n"
        report += f"Progress: {dashboard['progress_percent']}%\n"
    
    report += f"\nRECOMMENDATIONS\n{'=' * 60}\n"
    for rec in dashboard['recommendations']:
        report += f"• {rec}\n"
    
    return report


if __name__ == "__main__":
    print("Testing Gamification Module...\n")
    
    # Create test user
    tracker = ProgressTracker("test_user_001")
    
    # Simulate feature usage
    print("=" * 60)
    print("TEST 1: Using Features")
    print("=" * 60)
    result1 = tracker.mark_feature_used("business_plan")
    if result1.get('badge_earned', {}).get('newly_earned'):
        badge = result1['badge_earned']['badge']
        print(f"Badge earned: {badge['icon']} {badge['name']} (+{badge['points']} points)")
    
    result2 = tracker.mark_feature_used("finance_options")
    result3 = tracker.mark_feature_used("risk_assessment")
    
    # Get dashboard
    print("\n" + "=" * 60)
    print("TEST 2: Progress Dashboard")
    print("=" * 60)
    dashboard = tracker.get_dashboard()
    print(f"Level: {dashboard['current_level']} - {dashboard['current_title']}")
    print(f"Total Points: {dashboard['total_points']}")
    print(f"Badges: {dashboard['badges_count']}/{dashboard['total_badges']}")
    print(f"Features Used: {dashboard['features_count']}/10")
    
    # Generate report
    print("\n" + "=" * 60)
    print("TEST 3: Achievement Report")
    print("=" * 60)
    report = generate_achievement_report("test_user_001")
    print(report[:400] + "...")