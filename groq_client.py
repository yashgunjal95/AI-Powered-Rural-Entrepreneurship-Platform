#groq_client.py
"""
Groq LLM client wrapper for Llama 3.3 70B model.
Provides simple interface for calling Groq API with streaming and sync support.
"""

import os
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

# Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = "llama-3.3-70b-versatile"
DEFAULT_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1024"))
DEFAULT_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))


def get_groq_client(max_tokens: int = DEFAULT_MAX_TOKENS, temperature: float = DEFAULT_TEMPERATURE) -> ChatGroq:
    """Get or create Groq client instance."""
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in environment variables")
    
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=MODEL_NAME,  # FIX: Added model parameter
        max_tokens=max_tokens,
        temperature=temperature,
        timeout=None,
        max_retries=2
    )


def call_llm(
    prompt: str,
    system_prompt: Optional[str] = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    temperature: float = DEFAULT_TEMPERATURE,
    stream: bool = False
) -> str:
    """
    Call Groq Llama 3.3 70B model with given prompt.
    
    Args:
        prompt: User prompt/query
        system_prompt: Optional system instructions
        max_tokens: Maximum tokens to generate (default: 1024)
        temperature: Sampling temperature 0-2 (default: 0.7)
        stream: Whether to stream response (default: False)
    
    Returns:
        Generated text response
    """
    try:
        client = get_groq_client(max_tokens=max_tokens, temperature=temperature)
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        # Make API call
        if stream:
            # Streaming mode
            response_text = ""
            for chunk in client.stream(messages):
                if hasattr(chunk, 'content'):
                    response_text += chunk.content
            return response_text
        else:
            # Synchronous mode
            response = client.invoke(messages)
            return response.content
    
    except Exception as e:
        print(f"⚠ Error calling Groq API: {str(e)}")
        return f"[Error: {str(e)}]"


def call_llm_json(
    prompt: str,
    system_prompt: Optional[str] = None,
    max_tokens: int = DEFAULT_MAX_TOKENS
) -> Dict[str, Any]:
    """
    Call LLM and parse response as JSON.
    
    Args:
        prompt: User prompt requesting JSON output
        system_prompt: Optional system instructions
        max_tokens: Maximum tokens to generate
    
    Returns:
        Parsed JSON dictionary or error dict
    """
    # Add JSON instruction to system prompt
    json_system = (system_prompt or "") + "\n\nYou must respond with valid JSON only. No markdown, no explanation."
    
    response_text = call_llm(
        prompt=prompt,
        system_prompt=json_system,
        max_tokens=max_tokens,
        temperature=0.3  # Lower temperature for structured output
    )
    
    try:
        # Try to extract JSON from markdown code blocks if present
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        
        return json.loads(response_text)
    except json.JSONDecodeError as e:
        print(f"⚠ Failed to parse JSON: {str(e)}")
        return {"error": "Failed to parse JSON response", "raw_response": response_text}


# Example usage for testing
if __name__ == "__main__":
    # Test basic call
    print("Testing Groq LLM client...\n")
    
    test_prompt = "Explain what a rural entrepreneur needs to start a small dairy business in 2-3 sentences."
    system = "You are a helpful business advisor for rural entrepreneurs in India."
    
    print(f"Prompt: {test_prompt}\n")
    response = call_llm(test_prompt, system_prompt=system, max_tokens=200)
    print(f"Response: {response}\n")
    
    # Test JSON mode
    print("\nTesting JSON mode...")
    json_prompt = "Create a simple business idea JSON with fields: name, description, budget. Choose a rural bakery."
    json_response = call_llm_json(json_prompt, max_tokens=300)
    print(f"JSON Response: {json.dumps(json_response, indent=2)}")