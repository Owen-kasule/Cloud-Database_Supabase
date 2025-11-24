"""
SoundHire Bookings Data Analysis (Module 2)

This script analyzes booking data from the SoundHire sound equipment rental system.
It answers key business questions about revenue, demand patterns, and service uptake.

Business Questions Analyzed:
1. Which packages generate the most revenue?
2. Which months have the most bookings?
3. How often do customers add the DJ service, and what revenue does it generate?

The script loads CSV data, cleans and validates it, performs aggregations,
and generates visualizations to help understand rental business performance.

Author: Owen Kasule
Date: November 2025
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from analysis.dashboard import generate_html_dashboard


# Define file paths relative to this script's location
# This ensures the script works regardless of where it's executed from
DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "bookings.csv"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs"


def load_bookings(csv_path: Path) -> pd.DataFrame:
    """
    Load and clean the bookings CSV data.
    
    This function performs several critical data preparation steps:
    - Validates that the required file exists
    - Loads the CSV into a pandas DataFrame
    - Checks for required columns
    - Converts data types (dates, booleans, numerics)
    - Filters out cancelled bookings and invalid records
    - Calculates total revenue per booking
    
    Args:
        csv_path: Path object pointing to the bookings CSV file
        
    Returns:
        pd.DataFrame: Cleaned DataFrame ready for analysis, or None if file doesn't exist
        
    Raises:
        ValueError: If required columns are missing from the CSV
    """
    # First, check if the file actually exists before trying to load it
    if not csv_path.exists():
        print(f"❌ Error: Data file not found at {csv_path}")
        print("Please ensure bookings.csv is in the data/ folder.")
        return None
    
    print(f"📂 Loading data from {csv_path}...")
    
    # Load the CSV file into a pandas DataFrame
    df = pd.read_csv(csv_path)
    
    print(f"✅ Loaded {len(df)} rows from CSV")
    
    # Define which columns we absolutely need for our analysis
    required_columns = [
        'booking_id', 'event_date', 'package_name', 
        'package_price', 'dj_included', 'dj_fee', 'status'
    ]
    
    # Check if all required columns are present in the dataset
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    print("✅ All required columns present")
    
    # --- Data Type Conversions ---
    
    # Convert event_date from string to proper datetime objects
    # This allows us to extract month/year and perform date operations
    df['event_date'] = pd.to_datetime(df['event_date'], errors='coerce')
    
    # Convert dj_included to boolean
    # Handle multiple possible formats: "yes"/"no", "true"/"false", 1/0
    # We convert everything to lowercase and check against valid "yes" values
    df['dj_included'] = df['dj_included'].astype(str).str.lower().isin(['yes', 'true', '1', 'y'])
    
    # Ensure price and fee columns are numeric
    # errors='coerce' means invalid values become NaN instead of causing an error
    df['package_price'] = pd.to_numeric(df['package_price'], errors='coerce')
    df['dj_fee'] = pd.to_numeric(df['dj_fee'], errors='coerce')
    
    # Replace any NaN values in dj_fee with 0 (no DJ means no fee)
    df['dj_fee'] = df['dj_fee'].fillna(0)
    
    print("✅ Data types converted")
    
    # --- Data Filtering ---
    
    # Remove cancelled bookings since they don't represent actual business
    original_count = len(df)
    df = df[df['status'].str.lower() != 'cancelled']
    cancelled_count = original_count - len(df)
    
    if cancelled_count > 0:
        print(f"🗑️  Filtered out {cancelled_count} cancelled bookings")
    
    # Remove rows with missing event dates (can't analyze bookings without dates)
    df = df.dropna(subset=['event_date'])
    
    # Remove rows with invalid prices (negative or zero)
    df = df[df['package_price'] > 0]
    
    print(f"✅ Clean dataset: {len(df)} valid bookings")
    
    # --- Calculate Total Revenue ---
    
    # Total revenue per booking = package base price + DJ fee (if applicable)
    df['total_revenue'] = df['package_price'] + df['dj_fee']
    
    return df


def analyze_revenue_by_package(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze revenue generation by package type.
    
    This answers Q1: Which packages generate the most revenue?
    Groups bookings by package and calculates:
    - Number of bookings per package
    - Total revenue generated
    - Average revenue per booking
    
    Args:
        df: Cleaned bookings DataFrame
        
    Returns:
        pd.DataFrame: Summary statistics grouped by package, sorted by total revenue
    """
    print("\n" + "="*60)
    print("📊 REVENUE ANALYSIS BY PACKAGE")
    print("="*60)
    
    # Group all bookings by package_name and calculate aggregates
    package_summary = df.groupby('package_name').agg({
        'booking_id': 'count',        # Count how many bookings
        'total_revenue': ['sum', 'mean']  # Sum and average of revenue
    }).round(2)
    
    # Flatten the multi-level column names for easier access
    package_summary.columns = ['booking_count', 'total_revenue', 'avg_revenue']
    
    # Sort packages by total revenue (highest to lowest)
    package_summary = package_summary.sort_values('total_revenue', ascending=False)
    
    # Print a nicely formatted summary table
    print("\nPackage Performance Summary:")
    print("-" * 60)
    print(f"{'Package':<20} {'Bookings':>10} {'Total Rev':>12} {'Avg Rev':>12}")
    print("-" * 60)
    
    for package_name, row in package_summary.iterrows():
        print(f"{package_name:<20} {int(row['booking_count']):>10} "
              f"UGX {row['total_revenue']:>14,.0f} UGX {row['avg_revenue']:>14,.0f}")
    
    print("-" * 60)
    print(f"{'TOTAL':<20} {int(package_summary['booking_count'].sum()):>10} "
          f"UGX {package_summary['total_revenue'].sum():>14,.0f}")
    print()
    
    return package_summary


def plot_revenue_by_package(package_summary: pd.DataFrame, output_dir: Path) -> Path:
    """
    Generate a bar chart showing total revenue by package.
    
    Creates a visual representation of which packages are the top revenue generators.
    The chart is saved to the outputs/ folder for inclusion in reports.
    
    Args:
        package_summary: DataFrame with package revenue statistics
        output_dir: Path to the outputs folder where chart will be saved
        
    Returns:
        Path: Full path to the saved chart image
    """
    # Ensure the outputs directory exists (create it if it doesn't)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create a new figure with specific size (10 inches wide, 6 inches tall)
    plt.figure(figsize=(10, 6))
    
    # Create a bar chart
    # x-axis: package names, y-axis: total revenue
    # Use a professional color scheme
    plt.bar(package_summary.index, 
            package_summary['total_revenue'],
            color='steelblue',
            edgecolor='navy',
            alpha=0.8)
    
    # Add labels and title
    plt.xlabel('Package Name', fontsize=12, fontweight='bold')
    plt.ylabel('Total Revenue (UGX)', fontsize=12, fontweight='bold')
    plt.title('Total Revenue by Package', fontsize=14, fontweight='bold', pad=20)
    
    # Format y-axis to show currency with commas
    ax = plt.gca()
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'UGX {x:,.0f}'))
    
    # Rotate x-axis labels if needed to prevent overlap
    plt.xticks(rotation=45, ha='right')
    
    # Add a grid for easier reading (behind the bars)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Adjust layout to prevent label cutoff
    plt.tight_layout()
    
    # Save the figure to a PNG file
    output_path = output_dir / "revenue_by_package.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    
    # Close the figure to free up memory
    plt.close()
    
    print(f"📈 Chart saved to: {output_path}")
    
    return output_path


def analyze_bookings_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze booking demand patterns by month.
    
    This answers Q2: Which months have the most bookings?
    Extracts year-month from event dates and counts bookings per month.
    Helps identify peak seasons and plan inventory accordingly.
    
    Args:
        df: Cleaned bookings DataFrame
        
    Returns:
        pd.DataFrame: Monthly booking counts, sorted chronologically
    """
    print("\n" + "="*60)
    print("📅 MONTHLY BOOKING DEMAND ANALYSIS")
    print("="*60)
    
    # Extract year-month from event_date (e.g., "2025-01" for January 2025)
    # This groups bookings by month regardless of the specific day
    df['year_month'] = df['event_date'].dt.to_period('M')
    
    # Count bookings per month
    monthly_bookings = df.groupby('year_month').size().reset_index(name='booking_count')
    
    # Sort chronologically (earliest to latest)
    monthly_bookings = monthly_bookings.sort_values('year_month')
    
    # Print the monthly breakdown
    print("\nMonthly Booking Counts:")
    print("-" * 40)
    print(f"{'Month':<15} {'Bookings':>10}")
    print("-" * 40)
    
    for _, row in monthly_bookings.iterrows():
        print(f"{str(row['year_month']):<15} {row['booking_count']:>10}")
    
    print("-" * 40)
    print(f"{'TOTAL':<15} {monthly_bookings['booking_count'].sum():>10}")
    
    # Identify peak month
    peak_month = monthly_bookings.loc[monthly_bookings['booking_count'].idxmax()]
    print(f"\n🔥 Peak month: {peak_month['year_month']} with {peak_month['booking_count']} bookings")
    print()
    
    return monthly_bookings


def analyze_dj_uptake(df: pd.DataFrame) -> dict:
    """
    Analyze DJ service uptake and revenue contribution.
    
    This answers Q3: How often do customers add the DJ, and how much revenue
    does the DJ service generate compared to overall revenue?
    
    Calculates:
    - Percentage of bookings that include DJ service
    - Total DJ revenue vs. total overall revenue
    - DJ revenue as percentage of total business
    
    Args:
        df: Cleaned bookings DataFrame
        
    Returns:
        dict: Statistics about DJ service usage and revenue
    """
    print("\n" + "="*60)
    print("🎧 DJ SERVICE UPTAKE & REVENUE ANALYSIS")
    print("="*60)
    
    # Count total bookings
    total_bookings = len(df)
    
    # Count how many bookings included the DJ service
    dj_bookings = df['dj_included'].sum()  # sum() on boolean counts True values
    
    # Calculate DJ uptake percentage
    dj_uptake_pct = (dj_bookings / total_bookings * 100) if total_bookings > 0 else 0
    
    # Calculate DJ-specific revenue
    dj_revenue = df['dj_fee'].sum()
    
    # Calculate total business revenue
    total_revenue = df['total_revenue'].sum()
    
    # Calculate what percentage of revenue comes from DJ services
    dj_revenue_pct = (dj_revenue / total_revenue * 100) if total_revenue > 0 else 0
    
    # Create a dictionary with all the statistics
    stats = {
        'total_bookings': total_bookings,
        'dj_bookings': dj_bookings,
        'dj_uptake_pct': round(dj_uptake_pct, 1),
        'dj_revenue': round(dj_revenue, 2),
        'total_revenue': round(total_revenue, 2),
        'dj_revenue_pct': round(dj_revenue_pct, 1)
    }
    
    # Print a readable business summary
    print("\nDJ Service Statistics:")
    print("-" * 60)
    print(f"Total bookings: {stats['total_bookings']}")
    print(f"Bookings with DJ: {stats['dj_bookings']} ({stats['dj_uptake_pct']}%)")
    print(f"DJ revenue: UGX {stats['dj_revenue']:,.0f}")
    print(f"Total revenue: UGX {stats['total_revenue']:,.0f}")
    print(f"DJ revenue as % of total: {stats['dj_revenue_pct']}%")
    print()
    
    # Provide business insight
    print("💡 Business Insight:")
    if stats['dj_uptake_pct'] > 50:
        print(f"   The DJ service is very popular ({stats['dj_uptake_pct']}% uptake rate).")
        print(f"   It contributes {stats['dj_revenue_pct']}% of total revenue.")
    else:
        print(f"   The DJ service has moderate adoption ({stats['dj_uptake_pct']}% uptake).")
        print(f"   Consider promoting it more - it currently generates {stats['dj_revenue_pct']}% of revenue.")
    
    print()
    
    return stats


def main():
    """
    Main execution function.
    
    Orchestrates the entire analysis workflow:
    1. Load and clean data
    2. Analyze revenue by package (Q1)
    3. Generate revenue chart
    4. Analyze bookings by month (Q2)
    5. Analyze DJ service uptake (Q3)
    """
    print("=" * 60)
    print("🎵 SoundHire Bookings Data Analysis (Module 2)")
    print("=" * 60)
    print()
    
    # Step 1: Load the data
    df = load_bookings(DATA_PATH)
    
    # If loading failed or no data exists, stop here
    if df is None or df.empty:
        print("❌ No data found. Please check that bookings.csv exists in the data/ folder.")
        return
    
    # Step 2: Answer Q1 - Revenue by package
    print("\n[Q1] Analyzing revenue by package...")
    pkg_summary = analyze_revenue_by_package(df)
    
    # Generate and save the revenue chart
    plot_path = plot_revenue_by_package(pkg_summary, OUTPUT_DIR)
    
    # Step 3: Answer Q2 - Monthly demand
    print("\n[Q2] Analyzing bookings by month...")
    monthly_summary = analyze_bookings_by_month(df)
    
    # Step 4: Answer Q3 - DJ uptake and revenue
    print("\n[Q3] Analyzing DJ service uptake...")
    dj_stats = analyze_dj_uptake(df)
    
    # Step 5: Generate interactive HTML dashboard
    print("\n[📊 Generating Dashboard]")
    print("Creating interactive HTML dashboard for easy viewing...")
    dashboard_path = generate_html_dashboard(
        pkg_summary, 
        monthly_summary, 
        dj_stats, 
        plot_path, 
        OUTPUT_DIR
    )
    print(f"✅ Dashboard saved to: {dashboard_path}")
    print("   Open this file in your web browser to view the full report!")
    
    # Wrap up
    print("\n" + "=" * 60)
    print("✅ Analysis complete!")
    print(f"📊 Chart: {plot_path}")
    print(f"🌐 Dashboard: {dashboard_path}")
    print("=" * 60)


# Standard Python idiom: only run main() if this script is executed directly
# (not if it's imported as a module)
if __name__ == "__main__":
    main()
