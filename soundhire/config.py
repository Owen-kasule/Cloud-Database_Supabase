"""
Configuration module for SoundHire Cloud application.

This module handles loading environment variables from the .env file
and providing configuration settings to the rest of the application.

Before running the application:
1. Copy .env.example to .env
2. Fill in your Supabase URL and API key from your Supabase project dashboard
3. Never commit the .env file to version control (it's in .gitignore)
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv


def load_environment() -> None:
    """
    Load environment variables from .env file.
    
    This should be called once at application startup to ensure
    all configuration values are available.
    """
    load_dotenv()


def get_settings() -> Dict[str, Optional[str]]:
    """
    Retrieve application settings from environment variables.
    
    Returns:
        Dictionary containing SUPABASE_URL and SUPABASE_KEY
        
    Raises:
        ValueError: If required environment variables are missing
    """
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")
    
    # Validate that required settings are present
    if not supabase_url or not supabase_key:
        raise ValueError(
            "Missing required environment variables. "
            "Please ensure SUPABASE_URL and SUPABASE_ANON_KEY are set in your .env file. "
            "See .env.example for the template."
        )
    
    # Additional validation for URL format
    if not supabase_url.startswith("https://"):
        raise ValueError(
            "SUPABASE_URL must be a valid HTTPS URL. "
            "Check your Supabase project settings for the correct URL."
        )
    
    return {
        "SUPABASE_URL": supabase_url,
        "SUPABASE_KEY": supabase_key
    }


def get_supabase_url() -> str:
    """Get the Supabase project URL."""
    return get_settings()["SUPABASE_URL"]


def get_supabase_key() -> str:
    """Get the Supabase API key (anon or service role)."""
    return get_settings()["SUPABASE_KEY"]
