#utils.py
"""
Utility functions for text processing, language handling, and common operations.
"""

import re
from typing import Optional, Dict


# Language code mappings
LANGUAGE_CODES = {
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Telugu": "te",
    "Marathi": "mr",
    "Bengali": "bn",
    "Kannada": "kn",
    "Gujarati": "gu",
    "Malayalam": "ml",
    "Punjabi": "pa"
}

LANGUAGE_CODES_SARVAM = {
    "en": "en-IN",
    "hi": "hi-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "mr": "mr-IN",
    "bn": "bn-IN",
    "kn": "kn-IN",
    "gu": "gu-IN",
    "ml": "ml-IN",
    "pa": "pa-IN"
}


def normalize_text(text: str) -> str:
    """
    Normalize text by removing extra whitespace and special characters.
    
    Args:
        text: Input text to normalize
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """
    Safely truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum character length
        suffix: Suffix to add if truncated (default: "...")
    
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    # Truncate and add suffix
    return text[:max_length - len(suffix)].strip() + suffix


def get_language_code(language_name: str) -> str:
    """
    Get language code from language name.
    
    Args:
        language_name: Full language name (e.g., "Hindi")
    
    Returns:
        Language code (e.g., "hi")
    """
    return LANGUAGE_CODES.get(language_name, "en")


def get_sarvam_language_code(language_code: str) -> str:
    """
    Convert simple language code to Sarvam AI format.
    
    Args:
        language_code: Simple code like "hi", "en"
    
    Returns:
        Sarvam format code like "hi-IN", "en-IN"
    """
    return LANGUAGE_CODES_SARVAM.get(language_code, "en-IN")


def format_currency(amount: int) -> str:
    """
    Format amount in Indian currency format.
    
    Args:
        amount: Amount in rupees
    
    Returns:
        Formatted string like "₹1,50,000"
    """
    if amount < 0:
        return f"-₹{format_currency(abs(amount))[1:]}"
    
    # Convert to string and reverse for processing
    s = str(amount)
    if len(s) <= 3:
        return f"₹{s}"
    
    # Indian numbering: last 3 digits, then groups of 2
    result = s[-3:]
    s = s[:-3]
    
    while s:
        if len(s) <= 2:
            result = s + "," + result
            break
        else:
            result = s[-2:] + "," + result
            s = s[:-2]
    
    return f"₹{result}"


def extract_budget_from_text(text: str) -> Optional[int]:
    """
    Extract budget amount from user text using simple pattern matching.
    
    Args:
        text: User input text
    
    Returns:
        Extracted budget in rupees or None
    """
    # Look for patterns like "3 lakh", "50000", "₹2.5 lakh"
    patterns = [
        r'₹?\s*(\d+(?:\.\d+)?)\s*lakh',
        r'₹?\s*(\d+(?:\.\d+)?)\s*L',
        r'₹?\s*(\d{4,})',
    ]
    
    text_lower = text.lower()
    
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            amount_str = match.group(1)
            amount = float(amount_str)
            
            # Convert lakhs to rupees if needed
            if 'lakh' in text_lower or 'L' in text:
                amount *= 100000
            
            return int(amount)
    
    return None


def safe_get(dictionary: Dict, key: str, default: str = "N/A") -> str:
    """
    Safely get value from dictionary with default.
    
    Args:
        dictionary: Dictionary to query
        key: Key to look up
        default: Default value if key not found
    
    Returns:
        Value or default
    """
    value = dictionary.get(key, default)
    return value if value else default


# Example usage for testing
if __name__ == "__main__":
    print("Testing utility functions...\n")
    
    # Test text normalization
    messy_text = "  Hello    World!   \n  Extra   spaces  "
    print(f"Normalized: '{normalize_text(messy_text)}'")
    
    # Test truncation
    long_text = "This is a very long text that needs to be truncated for display purposes."
    print(f"Truncated: '{truncate_text(long_text, max_length=30)}'")
    
    # Test language codes
    print(f"\nHindi code: {get_language_code('Hindi')}")
    print(f"Sarvam format: {get_sarvam_language_code('hi')}")
    
    # Test currency formatting
    amounts = [5000, 150000, 2500000, 10000000]
    print("\nCurrency formatting:")
    for amt in amounts:
        print(f"  {amt:>10} → {format_currency(amt)}")
    
    # Test budget extraction
    test_texts = [
        "I need 3 lakh rupees",
        "Budget is ₹50000",
        "Around 2.5L required"
    ]
    print("\nBudget extraction:")
    for text in test_texts:
        budget = extract_budget_from_text(text)
        print(f"  '{text}' → {format_currency(budget) if budget else 'None'}")