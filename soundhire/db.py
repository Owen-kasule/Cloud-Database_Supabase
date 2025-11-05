"""
Database connection module for SoundHire Cloud.

This module provides functions to create and manage the Supabase client
connection that is used throughout the application for all database operations.
"""

from typing import Optional
from supabase import create_client, Client
from .config import get_supabase_url, get_supabase_key


# Global client instance (singleton pattern)
_supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    """
    Get or create a Supabase client instance.
    
    This function implements a singleton pattern - it creates the client
    on first call and reuses it for subsequent calls. This is efficient
    and maintains connection pooling.
    
    Returns:
        Configured Supabase client instance ready for database operations
        
    Raises:
        ValueError: If configuration is invalid
        Exception: If connection to Supabase fails
    """
    global _supabase_client
    
    # Return existing client if already initialized
    if _supabase_client is not None:
        return _supabase_client
    
    try:
        # Get configuration from environment
        url = get_supabase_url()
        key = get_supabase_key()
        
        # Create the Supabase client
        _supabase_client = create_client(url, key)
        
        return _supabase_client
        
    except ValueError as e:
        # Configuration error - provide helpful message
        raise ValueError(
            f"Failed to configure Supabase client: {str(e)}\n"
            "Please check your .env file configuration."
        ) from e
    except Exception as e:
        # Connection or other error
        raise Exception(
            f"Failed to connect to Supabase: {str(e)}\n"
            "Please verify your Supabase URL and API key are correct."
        ) from e


def reset_client() -> None:
    """
    Reset the global Supabase client.
    
    Useful for testing or when you need to reinitialize the connection
    with different credentials.
    """
    global _supabase_client
    _supabase_client = None
