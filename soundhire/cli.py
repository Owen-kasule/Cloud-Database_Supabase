"""
Command-Line Interface for SoundHire Cloud application.

This CLI provides commands for managing sound equipment rental packages and bookings.
All operations connect to a Supabase PostgreSQL database.

Available commands:
- list-packages: Show all available rental packages
- package-details: View detailed information about a specific package
- create-booking: Make a new rental reservation
- list-bookings: Show all existing bookings

Usage:
    python -m soundhire.cli <command> [options]
"""

import sys
import argparse
from typing import NoReturn
from .config import load_environment
from .db import get_supabase_client
from . import models
from . import availability


def format_currency(amount: float) -> str:
    """Format a number as currency (USD)."""
    return f"${amount:.2f}"


def command_list_packages(args) -> None:
    """
    List all available rental packages with their details.
    
    Shows: name, daily rate, stock, and a summary of included gear.
    """
    print("\n" + "="*80)
    print("SOUNDHIRE CLOUD - AVAILABLE PACKAGES")
    print("="*80 + "\n")
    
    try:
        client = get_supabase_client()
        packages = models.list_packages(client)
        
        if not packages:
            print("No packages found in the database.")
            return
        
        for pkg in packages:
            # Get package with gear contents
            full_pkg = models.get_package_with_contents(pkg["id"], client)
            
            print(f"📦 {full_pkg['name']} (ID: {full_pkg['id']})")
            print(f"   Daily Rate: {format_currency(full_pkg['daily_rate'])}")
            print(f"   Stock Available: {full_pkg['stock']}")
            
            if full_pkg.get("description"):
                print(f"   Description: {full_pkg['description']}")
            
            # Show included gear summary
            gear_items = full_pkg.get("gear_items", [])
            if gear_items:
                print(f"   Included Gear ({len(gear_items)} items):")
                for item in gear_items:
                    gear = item.get("gear", {})
                    qty = item.get("qty", 1)
                    gear_name = gear.get("name", "Unknown")
                    print(f"      • {qty}× {gear_name}")
            
            print()  # Blank line between packages
        
        print(f"Total packages: {len(packages)}\n")
        
    except Exception as e:
        print(f"❌ Error listing packages: {str(e)}", file=sys.stderr)
        sys.exit(1)


def command_package_details(args) -> None:
    """
    Show detailed information about a specific package.
    
    Includes full description and complete gear list with details.
    """
    package_id = args.id
    
    print("\n" + "="*80)
    print(f"PACKAGE DETAILS - ID {package_id}")
    print("="*80 + "\n")
    
    try:
        client = get_supabase_client()
        package = models.get_package_with_contents(package_id, client)
        
        if not package:
            print(f"❌ Package with ID {package_id} not found.")
            sys.exit(1)
        
        # Basic package info
        print(f"Name: {package['name']}")
        print(f"Daily Rate: {format_currency(package['daily_rate'])}")
        print(f"Stock: {package['stock']} available")
        print(f"Created: {package.get('created_at', 'N/A')}")
        
        if package.get("description"):
            print(f"\nDescription:\n{package['description']}")
        
        # Detailed gear list
        gear_items = package.get("gear_items", [])
        if gear_items:
            print(f"\n{'─'*80}")
            print("INCLUDED GEAR:")
            print(f"{'─'*80}\n")
            
            for item in gear_items:
                gear = item.get("gear", {})
                qty = item.get("qty", 1)
                notes = item.get("notes", "")
                
                print(f"• {gear.get('name', 'Unknown')} (Qty: {qty})")
                print(f"  Category: {gear.get('category', 'N/A')}")
                
                if gear.get("details"):
                    print(f"  Details: {gear['details']}")
                
                if notes:
                    print(f"  Notes: {notes}")
                
                print()  # Blank line between items
        else:
            print("\nNo gear items configured for this package.")
        
        print()
        
    except Exception as e:
        print(f"❌ Error retrieving package details: {str(e)}", file=sys.stderr)
        sys.exit(1)


def command_create_booking(args) -> None:
    """
    Create a new rental booking.
    
    This command:
    1. Validates the package exists
    2. Checks availability for the requested dates
    3. Calculates the total price
    4. Creates the booking if available
    """
    print("\n" + "="*80)
    print("CREATE NEW BOOKING")
    print("="*80 + "\n")
    
    try:
        client = get_supabase_client()
        
        # Validate package exists
        pkg_response = client.table("packages").select("name").eq("id", args.package_id).execute()
        if not pkg_response.data:
            print(f"❌ Package ID {args.package_id} not found.")
            sys.exit(1)
        
        package_name = pkg_response.data[0]["name"]
        
        # Display booking details
        print(f"Package: {package_name} (ID: {args.package_id})")
        print(f"Customer: {args.name}")
        print(f"Contact: {args.phone} | {args.email}")
        print(f"Dates: {args.start} to {args.end}")
        print(f"Quantity: {args.qty}")
        print(f"DJ Service: {'Yes' if args.include_dj else 'No'}")
        print()
        
        # Check availability
        print("Checking availability...")
        available, message = availability.is_package_available(
            args.package_id,
            args.start,
            args.end,
            args.qty,
            client
        )
        
        print(f"✓ {message}\n")
        
        if not available:
            print("❌ Booking cannot be created due to insufficient availability.")
            sys.exit(1)
        
        # Calculate price
        print("Calculating price...")
        total_price, breakdown = availability.calculate_total_price(
            args.package_id,
            args.start,
            args.end,
            args.qty,
            args.include_dj,
            client
        )
        
        print(availability.format_price_breakdown(breakdown))
        print()
        
        # Create the booking
        print("Creating booking...")
        booking = models.create_booking(
            package_id=args.package_id,
            customer_name=args.name,
            phone=args.phone,
            email=args.email,
            start_date=args.start,
            end_date=args.end,
            qty=args.qty,
            include_dj=args.include_dj,
            total_price=total_price,
            client=client
        )
        
        print(f"✅ Booking created successfully!")
        print(f"   Booking ID: {booking['id']}")
        print(f"   Status: {booking['status']}")
        print(f"   Total Price: {format_currency(total_price)}")
        print()
        
    except ValueError as e:
        print(f"❌ Validation error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error creating booking: {str(e)}", file=sys.stderr)
        sys.exit(1)


def command_list_bookings(args) -> None:
    """
    List all bookings in the system.
    
    Shows: booking ID, customer, package, dates, price, and status.
    """
    print("\n" + "="*80)
    print("ALL BOOKINGS")
    print("="*80 + "\n")
    
    try:
        client = get_supabase_client()
        bookings = models.list_bookings(client)
        
        if not bookings:
            print("No bookings found in the database.")
            return
        
        for booking in bookings:
            # Extract package name from nested object
            package_name = "Unknown"
            if booking.get("packages"):
                package_name = booking["packages"].get("name", "Unknown")
            
            # Format booking info
            print(f"🎫 Booking #{booking['id']} - {booking['status'].upper()}")
            print(f"   Customer: {booking['customer_name']}")
            print(f"   Contact: {booking['phone']} | {booking['email']}")
            print(f"   Package: {package_name}")
            print(f"   Dates: {booking['start_date']} to {booking['end_date']}")
            print(f"   Quantity: {booking['qty']}")
            
            if booking.get('include_dj'):
                print(f"   DJ Included: Yes")
            
            print(f"   Total Price: {format_currency(booking['total_price'])}")
            print(f"   Created: {booking.get('created_at', 'N/A')}")
            print()
        
        print(f"Total bookings: {len(bookings)}\n")
        
    except Exception as e:
        print(f"❌ Error listing bookings: {str(e)}", file=sys.stderr)
        sys.exit(1)


def main() -> NoReturn:
    """
    Main entry point for the CLI application.
    
    Parses command-line arguments and dispatches to appropriate command handler.
    """
    # Load environment variables from .env file
    load_environment()
    
    # Create main parser
    parser = argparse.ArgumentParser(
        description="SoundHire Cloud - Sound Equipment Rental Management",
        epilog="For more information, see README.md"
    )
    
    # Create subparsers for commands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # list-packages command
    subparsers.add_parser(
        "list-packages",
        help="List all available rental packages"
    )
    
    # package-details command
    details_parser = subparsers.add_parser(
        "package-details",
        help="Show detailed information about a specific package"
    )
    details_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Package ID to view"
    )
    
    # create-booking command
    booking_parser = subparsers.add_parser(
        "create-booking",
        help="Create a new rental booking"
    )
    booking_parser.add_argument("--package-id", type=int, required=True, help="Package ID to rent")
    booking_parser.add_argument("--name", type=str, required=True, help="Customer name")
    booking_parser.add_argument("--phone", type=str, required=True, help="Customer phone")
    booking_parser.add_argument("--email", type=str, required=True, help="Customer email")
    booking_parser.add_argument("--start", type=str, required=True, help="Start date (YYYY-MM-DD)")
    booking_parser.add_argument("--end", type=str, required=True, help="End date (YYYY-MM-DD)")
    booking_parser.add_argument("--qty", type=int, required=True, help="Quantity to rent")
    booking_parser.add_argument(
        "--include-dj",
        type=lambda x: x.lower() in ['true', '1', 'yes', 'y'],
        required=True,
        help="Include DJ service (true/false)"
    )
    
    # list-bookings command
    subparsers.add_parser(
        "list-bookings",
        help="List all bookings"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Dispatch to command handler
    if args.command == "list-packages":
        command_list_packages(args)
    elif args.command == "package-details":
        command_package_details(args)
    elif args.command == "create-booking":
        command_create_booking(args)
    elif args.command == "list-bookings":
        command_list_bookings(args)
    else:
        parser.print_help()
        sys.exit(1)
    
    sys.exit(0)


# Entry point when running as module: python -m soundhire.cli
if __name__ == "__main__":
    main()
