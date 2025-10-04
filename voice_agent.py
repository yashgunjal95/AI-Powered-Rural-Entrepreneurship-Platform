#voice_agent.py
"""
Interactive voice mentor agent for dialogue-based guidance.
Provides conversational AI assistance for entrepreneurs using voice or text.
"""

import json
from typing import Dict, Any, List, Optional, Tuple
from groq_client import call_llm


class VoiceMentor:
    """Interactive voice/text-based mentor for entrepreneurs."""
    
    def __init__(self, user_id: str):
        """Initialize voice mentor for user."""
        self.user_id = user_id
        self.conversation_history = []
        self.session_context = {}
    
    def start_session(self, user_profile: str, topic: str = "general") -> str:
        """
        Start a new mentorship session.
        
        Args:
            user_profile: Brief user profile
            topic: Session topic (general, finance, marketing, etc.)
        
        Returns:
            Welcome message
        """
        self.conversation_history = []
        self.session_context = {
            'user_profile': user_profile,
            'topic': topic,
            'questions_asked': 0,
            'insights_provided': 0
        }
        
        welcome = self._get_welcome_message(topic)
        self.conversation_history.append(('assistant', welcome))
        return welcome
    
    def _get_welcome_message(self, topic: str) -> str:
        """Generate contextual welcome message."""
        topic_intros = {
            'general': "Hello! I'm your AI business mentor. I'm here to help you build and grow your rural business. What would you like to discuss today?",
            'finance': "Welcome! Let's talk about financing your business. I can help you understand funding options, create budgets, and plan your finances. What's your main financial concern?",
            'marketing': "Great to connect! I'll help you reach more customers and grow your business. What aspect of marketing would you like to explore?",
            'risk': "Let's discuss managing risks in your business. Every business faces challenges, but we can prepare for them together. What concerns you most?",
            'sustainability': "Wonderful! Let's make your business environmentally and socially sustainable. This can also open new opportunities. Where shall we start?"
        }
        return topic_intros.get(topic, topic_intros['general'])
    
    def process_message(self, user_message: str) -> str:
        """
        Process user message and generate mentor response.
        
        Args:
            user_message: User's question or statement
        
        Returns:
            Mentor's response
        """
        self.conversation_history.append(('user', user_message))
        self.session_context['questions_asked'] += 1
        
        # Build context for LLM
        context = self._build_conversation_context()
        
        # Generate response
        response = self._generate_mentor_response(user_message, context)
        
        self.conversation_history.append(('assistant', response))
        self.session_context['insights_provided'] += 1
        
        return response
    
    def _build_conversation_context(self) -> str:
        """Build conversation context from history."""
        context_parts = [f"User Profile: {self.session_context.get('user_profile', 'Rural entrepreneur')}"]
        context_parts.append(f"Topic: {self.session_context.get('topic', 'general')}")
        
        # Include last 5 exchanges for context
        recent_history = self.conversation_history[-10:]
        if recent_history:
            context_parts.append("\nRecent conversation:")
            for role, message in recent_history:
                context_parts.append(f"{role.capitalize()}: {message}")
        
        return "\n".join(context_parts)
    
    def _generate_mentor_response(self, user_message: str, context: str) -> str:
        """Generate contextual mentor response using LLM."""
        system_prompt = """You are an experienced business mentor specializing in rural entrepreneurship in India.

Your role:
- Provide practical, actionable advice
- Ask clarifying questions to understand needs better
- Be encouraging but realistic
- Use simple language suitable for rural entrepreneurs
- Reference Indian context, schemes, and examples
- Keep responses conversational and under 100 words
- End with a follow-up question to keep conversation going

Guidelines:
- Don't just provide information, engage in dialogue
- Understand the entrepreneur's specific situation
- Break complex topics into simple steps
- Share relevant examples from rural India
- Be supportive and build confidence"""
        
        prompt = f"""Conversation Context:
{context}

User's latest message: {user_message}

Respond as a helpful mentor. Keep it conversational, practical, and encouraging."""
        
        response = call_llm(prompt, system_prompt=system_prompt, max_tokens=200, temperature=0.8)
        return response
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Get summary of current session.
        
        Returns:
            Session statistics and summary
        """
        if len(self.conversation_history) < 2:
            return {
                'session_active': False,
                'message': 'No active session'
            }
        
        # Extract key topics discussed
        user_messages = [msg for role, msg in self.conversation_history if role == 'user']
        all_text = " ".join(user_messages)
        
        # Simple keyword detection
        topics_discussed = []
        keywords = {
            'finance': ['money', 'loan', 'funding', 'budget', 'cost'],
            'marketing': ['customer', 'market', 'sell', 'promotion'],
            'production': ['produce', 'manufacture', 'product', 'quality'],
            'challenges': ['problem', 'challenge', 'difficult', 'worry']
        }
        
        for topic, words in keywords.items():
            if any(word in all_text.lower() for word in words):
                topics_discussed.append(topic)
        
        return {
            'session_active': True,
            'topic': self.session_context.get('topic'),
            'exchanges': len(self.conversation_history) // 2,
            'questions_asked': self.session_context['questions_asked'],
            'topics_discussed': topics_discussed,
            'duration_messages': len(self.conversation_history)
        }
    
    def suggest_next_steps(self) -> List[str]:
        """Suggest next actions based on conversation."""
        summary = self.get_session_summary()
        suggestions = []
        
        if 'finance' in summary.get('topics_discussed', []):
            suggestions.append("Explore financing options on the platform")
            suggestions.append("Use financial calculator to plan your budget")
        
        if 'marketing' in summary.get('topics_discussed', []):
            suggestions.append("Generate marketing content for your business")
            suggestions.append("Check marketplace integration options")
        
        if 'challenges' in summary.get('topics_discussed', []):
            suggestions.append("Complete risk assessment to identify solutions")
            suggestions.append("Find a mentor for ongoing guidance")
        
        if not suggestions:
            suggestions = [
                "Create a comprehensive business plan",
                "Assess your business risks",
                "Explore collaboration opportunities"
            ]
        
        return suggestions[:3]


def run_interactive_session(user_profile: str, topic: str = "general") -> None:
    """
    Run interactive voice mentor session (for CLI testing).
    
    Args:
        user_profile: User profile description
        topic: Session topic
    """
    mentor = VoiceMentor("demo_user")
    print("\n" + "=" * 60)
    print("INTERACTIVE VOICE MENTOR SESSION")
    print("=" * 60)
    print("Type 'exit' to end session\n")
    
    # Start session
    welcome = mentor.start_session(user_profile, topic)
    print(f"Mentor: {welcome}\n")
    
    # Conversation loop
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['exit', 'quit', 'bye']:
            print("\nMentor: Great talking with you! Remember, every small step counts. Good luck with your business!\n")
            break
        
        if not user_input:
            continue
        
        response = mentor.process_message(user_input)
        print(f"\nMentor: {response}\n")
    
    # Show summary
    summary = mentor.get_session_summary()
    print("\n" + "=" * 60)
    print("SESSION SUMMARY")
    print("=" * 60)
    print(f"Total exchanges: {summary.get('exchanges', 0)}")
    print(f"Topics discussed: {', '.join(summary.get('topics_discussed', ['general']))}")
    
    print("\nSuggested next steps:")
    for i, step in enumerate(mentor.suggest_next_steps(), 1):
        print(f"{i}. {step}")
    print()


def create_guided_workflow(business_stage: str) -> List[Dict[str, str]]:
    """
    Create guided question workflow based on business stage.
    
    Args:
        business_stage: Stage of business (idea, startup, growing, established)
    
    Returns:
        List of guided questions
    """
    workflows = {
        'idea': [
            {'question': 'What problem are you trying to solve with your business?', 'purpose': 'Validate need'},
            {'question': 'Who are your target customers?', 'purpose': 'Define market'},
            {'question': 'What makes your solution different?', 'purpose': 'Identify USP'},
            {'question': 'How much money do you need to start?', 'purpose': 'Budget planning'},
            {'question': 'What resources do you already have?', 'purpose': 'Asset mapping'}
        ],
        'startup': [
            {'question': 'Have you made your first sale yet?', 'purpose': 'Validate market'},
            {'question': 'What is your biggest challenge right now?', 'purpose': 'Identify bottleneck'},
            {'question': 'How are you currently finding customers?', 'purpose': 'Marketing assessment'},
            {'question': 'Is your cash flow positive?', 'purpose': 'Financial health'},
            {'question': 'What help do you need most urgently?', 'purpose': 'Prioritize support'}
        ],
        'growing': [
            {'question': 'What is stopping you from growing faster?', 'purpose': 'Growth barriers'},
            {'question': 'Are you ready to hire more people?', 'purpose': 'Team building'},
            {'question': 'Have you considered partnerships?', 'purpose': 'Collaboration'},
            {'question': 'What is your plan for the next 6 months?', 'purpose': 'Strategic planning'},
            {'question': 'How do you measure success?', 'purpose': 'Metrics definition'}
        ]
    }
    
    return workflows.get(business_stage, workflows['idea'])


if __name__ == "__main__":
    print("Testing Voice Mentor Module...\n")
    
    # Test 1: Basic conversation
    print("=" * 60)
    print("TEST 1: Single Exchange")
    print("=" * 60)
    
    mentor = VoiceMentor("test_user")
    welcome = mentor.start_session("Rural farmer wanting to start organic vegetable business", "general")
    print(f"Welcome: {welcome[:100]}...")
    
    response = mentor.process_message("I want to start organic farming but don't know where to begin")
    print(f"\nResponse: {response[:150]}...")
    
    # Test 2: Session summary
    print("\n" + "=" * 60)
    print("TEST 2: Session Summary")
    print("=" * 60)
    
    mentor.process_message("I need help with marketing")
    mentor.process_message("What about financing options?")
    
    summary = mentor.get_session_summary()
    print(f"Exchanges: {summary['exchanges']}")
    print(f"Topics: {summary.get('topics_discussed', [])}")
    
    # Test 3: Guided workflow
    print("\n" + "=" * 60)
    print("TEST 3: Guided Workflow")
    print("=" * 60)
    
    workflow = create_guided_workflow('idea')
    print(f"Questions for 'idea' stage: {len(workflow)}")
    print(f"First question: {workflow[0]['question']}")
    
    # Uncomment to run interactive session:
    # run_interactive_session("Rural entrepreneur with handicraft business", "marketing")