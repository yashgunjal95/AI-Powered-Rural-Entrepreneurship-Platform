#speech_utils.py
"""
Speech utilities for Sarvam AI integration.
Provides speech-to-text (STT) and text-to-speech (TTS) functionality.
"""

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Configuration
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")

# Import Sarvam AI SDK if available
try:
    from sarvamai import SarvamAI
    SARVAM_AVAILABLE = True
except ImportError:
    SARVAM_AVAILABLE = False
    print("⚠ sarvamai package not installed. Install with: pip install sarvamai")


def get_sarvam_client():
    """Get Sarvam AI client instance."""
    if not SARVAM_API_KEY:
        raise ValueError("SARVAM_API_KEY not set in environment variables")
    
    if not SARVAM_AVAILABLE:
        raise ImportError("sarvamai package not installed")
    
    return SarvamAI(api_subscription_key=SARVAM_API_KEY)


def transcribe_audio(file_bytes: bytes, language: str = "en-IN") -> Optional[str]:
    """
    Transcribe audio to text using Sarvam AI STT.
    """
    if not SARVAM_API_KEY:
        print("⚠ SARVAM_API_KEY not set. Using mock transcription.")
        return "[Mock transcription: User described their business idea in audio]"
    
    if not SARVAM_AVAILABLE:
        print("⚠ sarvamai package not installed. Using mock transcription.")
        return "[Mock transcription: User described their business idea in audio]"
    
    try:
        client = get_sarvam_client()
        
        # Save bytes to temporary file - FIX: Close file before passing to API
        import tempfile
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".ogg")
        tmp_file.write(file_bytes)
        tmp_file.close()  # Close the file before using it
        tmp_file_path = tmp_file.name
        
        try:
            # Open file again for reading
            with open(tmp_file_path, "rb") as audio_file:
                response = client.speech_to_text.translate(
                    file=audio_file,
                    model="saaras:v2.5"
                )
            
            if hasattr(response, 'transcript'):
                return response.transcript
            elif isinstance(response, dict):
                return response.get('transcript', str(response))
            else:
                return str(response)
        
        finally:
            # Clean up temporary file
            try:
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)
            except Exception as cleanup_error:
                print(f"⚠ Could not delete temp file: {cleanup_error}")
    
    except Exception as e:
        print(f"⚠ Error in transcribe_audio: {str(e)}")
        return None


def synthesize_speech(text: str, language: str = "en-IN") -> Optional[bytes]:
    """
    Convert text to speech using Sarvam AI TTS.
    NOTE: TTS feature is currently disabled - returning mock data.
    """
    # TTS is not implemented - return mock data
    return b"MOCK_AUDIO_BYTES"


if __name__ == "__main__":
    print("Testing Sarvam AI Speech Utils...\n")
    print("STT: Ready for audio file upload through Streamlit")
    print("TTS: Not yet implemented")