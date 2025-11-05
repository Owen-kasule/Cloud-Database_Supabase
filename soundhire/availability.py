"""
Business logic for availability checking and price calculation.

This module contains the core business rules for the SoundHire rental system:
- Checking if a package is available for a given date range
- Calculating total rental price including optional DJ service
- Computing rental duration (number of days)
"""

from datetime import datetime, date
from typing import Optional
from supabase import Client
from .models import get_bookings_for_package, get_dj_rate
from .db import get_supabase_client


def calculate_rental_days(start_date: str, end_date: str) -> int:
    """
    Calculate the number of rental days (inclusive).
    
    Rental period includes both the start and end dates.
    For example: Nov 10 to Nov 12 = 3 days (10th, 11th, 12th)
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        
    Returns:
        Number of days in the rental period (minimum 1)
        
    Example:
        calculate_rental_days("2025-11-10", "2025-11-12") returns 3
        calculate_rental_days("2025-11-10", "2025-11-10") returns 1
    """
    # Parse the date strings
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    # Calculate difference and add 1 (inclusive of both dates)
    days = (end - start).days + 1
    
    # Ensure at least 1 day
    return max(1, days)


def is_package_available(
    package_id: int,
    start_date: str,
    end_date: str,
    qty: int,
    client: Optional[Client] = None
) -> tuple[bool, str]:
    """
    Check if a package is available for the requested date range and quantity.
    
    Availability logic:
    1. Get the package's total stock
    2. Find all overlapping bookings for this date range
    3. Sum the quantities of overlapping bookings
    4. Check if: requested_qty + overlapping_qty <= stock
    
    Two bookings overlap if:
        requested_start <= existing_end AND requested_end >= existing_start
    
    Args:
        package_id: ID of the package to check
        start_date: Rental start date (YYYY-MM-DD)
        end_date: Rental end date (YYYY-MM-DD)
        qty: Number of packages requested
        client: Supabase client (optional)
        
    Returns:
        Tuple of (is_available: bool, message: str)
        - If available: (True, "Package is available")
        - If not: (False, "Reason why not available")
        
    Example:
        available, msg = is_package_available(1, "2025-11-10", "2025-11-12", 1)
        if available:
            # Proceed with booking
        else:
            print(f"Cannot book: {msg}")
    """
    if client is None:
        client = get_supabase_client()
    
    # Get the package to check stock
    pkg_response = client.table("packages").select("name, stock").eq("id", package_id).execute()
    
    if not pkg_response.data:
        return False, f"Package {package_id} not found"
    
    package = pkg_response.data[0]
    stock = package["stock"]
    package_name = package["name"]
    
    # Check if requested quantity exceeds total stock
    if qty > stock:
        return False, f"Requested quantity ({qty}) exceeds total stock ({stock}) for {package_name}"
    
    # Get all overlapping bookings
    overlapping_bookings = get_bookings_for_package(package_id, start_date, end_date, client)
    
    # Calculate total quantity already booked for this time period
    booked_qty = sum(booking["qty"] for booking in overlapping_bookings)
    
    # Check if enough stock remains
    remaining = stock - booked_qty
    
    if qty > remaining:
        return False, (
            f"Insufficient availability for {package_name}. "
            f"Requested: {qty}, Available: {remaining}, "
            f"Already booked: {booked_qty}/{stock}"
        )
    
    # Package is available!
    return True, f"{package_name} is available ({remaining} of {stock} in stock for this period)"


def calculate_total_price(
    package_id: int,
    start_date: str,
    end_date: str,
    qty: int,
    include_dj: bool,
    client: Optional[Client] = None
) -> tuple[float, dict]:
    """
    Calculate the total price for a rental booking.
    
    Price calculation formula:
    - Base price = daily_rate * number_of_days * quantity
    - If DJ included: add (dj_daily_rate * number_of_days * quantity)
    - Total = base_price + dj_price
    
    Args:
        package_id: ID of package being rented
        start_date: Rental start date (YYYY-MM-DD)
        end_date: Rental end date (YYYY-MM-DD)
        qty: Number of packages being rented
        include_dj: Whether to include DJ service
        client: Supabase client (optional)
        
    Returns:
        Tuple of (total_price: float, breakdown: dict)
        The breakdown dict contains:
            - days: number of rental days
            - daily_rate: package daily rate
            - qty: quantity
            - base_price: equipment rental subtotal
            - dj_rate: DJ daily rate (if applicable)
            - dj_price: DJ service subtotal (if applicable)
            - total: final total price
            
    Example:
        total, breakdown = calculate_total_price(1, "2025-11-10", "2025-11-12", 1, True)
        print(f"Total: ${total:.2f}")
        print(f"Breakdown: {breakdown}")
    """
    if client is None:
        client = get_supabase_client()
    
    # Get package daily rate
    pkg_response = client.table("packages").select("daily_rate").eq("id", package_id).execute()
    
    if not pkg_response.data:
        raise ValueError(f"Package {package_id} not found")
    
    daily_rate = float(pkg_response.data[0]["daily_rate"])
    
    # Calculate number of days
    days = calculate_rental_days(start_date, end_date)
    
    # Calculate base equipment rental price
    base_price = daily_rate * days * qty
    
    # Initialize breakdown
    breakdown = {
        "days": days,
        "daily_rate": daily_rate,
        "qty": qty,
        "base_price": base_price,
        "dj_rate": 0.0,
        "dj_price": 0.0,
        "total": base_price
    }
    
    # Add DJ service if requested
    if include_dj:
        dj_rate = get_dj_rate(client)
        dj_price = dj_rate * days * qty
        
        breakdown["dj_rate"] = dj_rate
        breakdown["dj_price"] = dj_price
        breakdown["total"] = base_price + dj_price
    
    return breakdown["total"], breakdown


def format_price_breakdown(breakdown: dict) -> str:
    """
    Format a price breakdown dictionary into a human-readable string.
    
    Args:
        breakdown: Dictionary from calculate_total_price()
        
    Returns:
        Formatted multi-line string showing price calculation
        
    Example output:
        Equipment: $75.00/day × 3 days × 1 qty = $225.00
        DJ Service: $150.00/day × 3 days × 1 qty = $450.00
        Total: $675.00
    """
    lines = []
    
    # Equipment line
    lines.append(
        f"Equipment: ${breakdown['daily_rate']:.2f}/day × {breakdown['days']} days × "
        f"{breakdown['qty']} qty = ${breakdown['base_price']:.2f}"
    )
    
    # DJ line if applicable
    if breakdown['dj_price'] > 0:
        lines.append(
            f"DJ Service: ${breakdown['dj_rate']:.2f}/day × {breakdown['days']} days × "
            f"{breakdown['qty']} qty = ${breakdown['dj_price']:.2f}"
        )
    
    # Total
    lines.append(f"Total: ${breakdown['total']:.2f}")
    
    return "\n".join(lines)
