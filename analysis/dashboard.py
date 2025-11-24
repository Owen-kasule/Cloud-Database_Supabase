"""
SoundHire Dashboard Generator

This module creates an interactive HTML dashboard that displays
booking analysis results in a user-friendly web interface.
Normal users can simply open the HTML file in their browser to view
all the charts, statistics, and insights without needing to run Python code.

Author: Owen Kasule
Date: November 2025
"""

from pathlib import Path
from datetime import datetime
import base64
import pandas as pd
import json


def generate_html_dashboard(
    package_summary,
    monthly_summary,
    dj_stats,
    chart_path: Path,
    output_dir: Path
) -> Path:
    """
    Generate an interactive HTML dashboard with all analysis results.
    
    This creates a standalone HTML file that can be opened in any web browser.
    It includes:
    - Executive summary with key metrics
    - Revenue breakdown by package (table and chart)
    - Monthly booking trends
    - DJ service adoption statistics
    - Visual charts embedded directly in the page
    - Interactive filtering, sorting, and data exploration features
    
    Args:
        package_summary: DataFrame with package revenue stats
        monthly_summary: DataFrame with monthly booking counts
        dj_stats: Dictionary with DJ service statistics
        chart_path: Path to the revenue chart image
        output_dir: Directory where HTML file will be saved
        
    Returns:
        Path: Full path to the generated HTML dashboard file
    """
    # Load the raw CSV data for interactive features
    csv_path = output_dir.parent / "data" / "bookings.csv"
    bookings_df = pd.read_csv(csv_path)
    
    # Convert DataFrame to JSON for JavaScript
    bookings_json = bookings_df.to_json(orient='records')
    
    # Convert the chart image to base64 so it can be embedded in HTML
    # This makes the HTML file completely self-contained
    with open(chart_path, 'rb') as img_file:
        chart_base64 = base64.b64encode(img_file.read()).decode('utf-8')
    
    # Build the package revenue table HTML
    package_rows = ""
    for package_name, row in package_summary.iterrows():
        package_rows += f"""
            <tr>
                <td>{package_name}</td>
                <td>{int(row['booking_count'])}</td>
                <td>UGX {row['total_revenue']:,.0f}</td>
                <td>UGX {row['avg_revenue']:,.0f}</td>
            </tr>
        """
    
    # Build the monthly bookings table HTML
    monthly_rows = ""
    for _, row in monthly_summary.iterrows():
        monthly_rows += f"""
            <tr>
                <td>{str(row['year_month'])}</td>
                <td>{row['booking_count']}</td>
            </tr>
        """
    
    # Calculate some summary statistics for the executive summary
    total_bookings = dj_stats['total_bookings']
    total_revenue = dj_stats['total_revenue']
    avg_booking_value = total_revenue / total_bookings if total_bookings > 0 else 0
    
    # Create the complete HTML document with interactive features
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SoundHire Interactive Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            padding: 20px;
            color: #333;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #000000 0%, #2d2d2d 100%);
            color: white;
            padding: 40px;
            text-align: center;
            border-bottom: 3px solid #4a4a4a;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}
        
        .card {{
            background: linear-gradient(135deg, #1a1a1a 0%, #333333 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
            transition: transform 0.3s ease;
            border: 1px solid #4a4a4a;
        }}
        
        .card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.4);
        }}
        
        .card h3 {{
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .card .value {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .section {{
            margin-bottom: 50px;
        }}
        
        .section h2 {{
            color: #1a1a1a;
            font-size: 1.8em;
            margin-bottom: 20px;
            border-bottom: 3px solid #2d2d2d;
            padding-bottom: 10px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-radius: 8px;
            overflow: hidden;
        }}
        
        th {{
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #f0f0f0;
        }}
        
        tr:hover {{
            background-color: #f8f9fa;
        }}
        
        .chart-container {{
            margin: 30px 0;
            text-align: center;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
        }}
        
        .chart-container img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        .insight-box {{
            background: #f5f5f5;
            border-left: 4px solid #2d2d2d;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        
        .insight-box h4 {{
            color: #1a1a1a;
            margin-bottom: 10px;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }}
        
        /* Interactive Controls */
        .controls {{
            background: white;
            padding: 25px;
            margin: 20px 0;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .control-group {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }}
        
        .filter-control {{
            display: flex;
            flex-direction: column;
        }}
        
        .filter-control label {{
            font-weight: 600;
            margin-bottom: 8px;
            color: #1a1a1a;
            font-size: 0.9em;
            text-transform: uppercase;
        }}
        
        .filter-control select, .filter-control input {{
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 1em;
            transition: border-color 0.3s;
        }}
        
        .filter-control select:focus, .filter-control input:focus {{
            outline: none;
            border-color: #2d2d2d;
        }}
        
        .btn {{
            padding: 10px 20px;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-weight: 600;
            transition: transform 0.2s;
            text-transform: uppercase;
            font-size: 0.9em;
        }}
        
        .btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.5);
            background: linear-gradient(135deg, #2d2d2d 0%, #4a4a4a 100%);
        }}
        
        .btn-secondary {{
            background: linear-gradient(135deg, #6c757d 0%, #495057 100%);
        }}
        
        .stats-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 15px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        
        .sortable {{
            cursor: pointer;
            user-select: none;
            position: relative;
        }}
        
        .sortable:hover {{
            background-color: rgba(255,255,255,0.1);
        }}
        
        .sortable::after {{
            content: ' ⇅';
            opacity: 0.5;
        }}
        
        .hidden {{
            display: none;
        }}
        
        .chart-wrapper {{
            position: relative;
            height: 400px;
            margin: 20px 0;
        }}
        
        @media print {{
            body {{
                background: white;
            }}
            .container {{
                box-shadow: none;
            }}
            .controls {{
                display: none;
            }}
        }}
    </style>
</head>
<body>
    <script>
        // Store the bookings data globally for filtering
        const allBookings = {bookings_json};
        let filteredBookings = [...allBookings];
    </script>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>🎵 SoundHire Interactive Dashboard</h1>
            <p>Real-Time Booking & Revenue Analysis</p>
            <p style="font-size: 0.9em; margin-top: 10px;">Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>
        
        <!-- Interactive Controls -->
        <div class="content">
            <div class="controls">
                <h3 style="color: #1a1a1a; margin-bottom: 15px;">🎛️ Interactive Filters & Controls</h3>
                <p style="margin-bottom: 15px; color: #666;">Use these controls to filter and analyze specific data segments</p>
                
                <div class="control-group">
                    <div class="filter-control">
                        <label for="packageFilter">📦 Package Type</label>
                        <select id="packageFilter" onchange="applyFilters()">
                            <option value="all">All Packages</option>
                            <option value="Basic Sound Package">Basic Sound Package</option>
                            <option value="Standard Sound Package">Standard Sound Package</option>
                            <option value="Premium Sound Package">Premium Sound Package</option>
                        </select>
                    </div>
                    
                    <div class="filter-control">
                        <label for="djFilter">🎧 DJ Service</label>
                        <select id="djFilter" onchange="applyFilters()">
                            <option value="all">All Bookings</option>
                            <option value="yes">With DJ Only</option>
                            <option value="no">Without DJ Only</option>
                        </select>
                    </div>
                    
                    <div class="filter-control">
                        <label for="monthFilter">📅 Month</label>
                        <select id="monthFilter" onchange="applyFilters()">
                            <option value="all">All Months</option>
                            <option value="2025-01">January 2025</option>
                            <option value="2025-02">February 2025</option>
                            <option value="2025-03">March 2025</option>
                            <option value="2025-04">April 2025</option>
                            <option value="2025-05">May 2025</option>
                            <option value="2025-06">June 2025</option>
                            <option value="2025-07">July 2025</option>
                            <option value="2025-08">August 2025</option>
                            <option value="2025-09">September 2025</option>
                            <option value="2025-10">October 2025</option>
                            <option value="2025-11">November 2025</option>
                            <option value="2025-12">December 2025</option>
                        </select>
                    </div>
                    
                    <div class="filter-control">
                        <label for="statusFilter">📊 Status</label>
                        <select id="statusFilter" onchange="applyFilters()">
                            <option value="all">All Status</option>
                            <option value="confirmed">Confirmed Only</option>
                            <option value="cancelled">Cancelled Only</option>
                        </select>
                    </div>
                </div>
                
                <div style="display: flex; gap: 10px; margin-top: 20px;">
                    <button class="btn" onclick="applyFilters()">🔍 Apply Filters</button>
                    <button class="btn btn-secondary" onclick="resetFilters()">🔄 Reset All</button>
                    <button class="btn btn-secondary" onclick="exportData()">💾 Export CSV</button>
                </div>
                
                <div id="filterStats" class="stats-row">
                    <span><strong>Showing:</strong> <span id="filteredCount">{total_bookings}</span> bookings</span>
                    <span><strong>Total Revenue:</strong> <span id="filteredRevenue">UGX {total_revenue:,.0f}</span></span>
                    <span><strong>Avg Booking:</strong> <span id="filteredAvg">UGX {avg_booking_value:,.0f}</span></span>
                </div>
            </div>
        </div>
        
        <!-- Main Content -->
        <div class="content">
            <!-- Executive Summary Cards -->
            <div class="summary-cards">
                <div class="card">
                    <h3>Total Bookings</h3>
                    <div class="value">{total_bookings}</div>
                    <p>Confirmed reservations</p>
                </div>
                <div class="card">
                    <h3>Total Revenue</h3>
                    <div class="value">UGX {total_revenue:,.0f}</div>
                    <p>All packages combined</p>
                </div>
                <div class="card">
                    <h3>Average Booking</h3>
                    <div class="value">UGX {avg_booking_value:,.0f}</div>
                    <p>Per reservation</p>
                </div>
                <div class="card">
                    <h3>DJ Uptake Rate</h3>
                    <div class="value">{dj_stats['dj_uptake_pct']}%</div>
                    <p>{dj_stats['dj_bookings']} bookings with DJ</p>
                </div>
            </div>
            
            <!-- Q1: Revenue by Package -->
            <div class="section">
                <h2>📊 Q1: Revenue by Package</h2>
                <p style="margin-bottom: 20px;">Analysis of which equipment packages generate the most revenue for the business.</p>
                
                <table>
                    <thead>
                        <tr>
                            <th>Package Name</th>
                            <th>Bookings</th>
                            <th>Total Revenue</th>
                            <th>Average Revenue</th>
                        </tr>
                    </thead>
                    <tbody>
                        {package_rows}
                        <tr style="background: #f0f0f0; font-weight: bold;">
                            <td>TOTAL</td>
                            <td>{int(package_summary['booking_count'].sum())}</td>
                            <td>UGX {package_summary['total_revenue'].sum():,.0f}</td>
                            <td>-</td>
                        </tr>
                    </tbody>
                </table>
                
                <div class="chart-wrapper">
                    <canvas id="revenueChart"></canvas>
                </div>
                
                <div class="insight-box">
                    <h4>💡 Key Insight</h4>
                    <p>The <strong>Premium Sound Package</strong> is the top revenue generator with UGX {package_summary.loc['Premium Sound Package', 'total_revenue']:,.0f}, 
                    despite being the most expensive option. This indicates strong demand for high-quality equipment packages.</p>
                </div>
            </div>
            
            <!-- Q2: Monthly Demand -->
            <div class="section">
                <h2>📅 Q2: Booking Demand by Month</h2>
                <p style="margin-bottom: 20px;">Monthly booking patterns help identify peak seasons for equipment rental.</p>
                
                <table>
                    <thead>
                        <tr>
                            <th>Month</th>
                            <th>Number of Bookings</th>
                        </tr>
                    </thead>
                    <tbody>
                        {monthly_rows}
                        <tr style="background: #f0f0f0; font-weight: bold;">
                            <td>TOTAL</td>
                            <td>{monthly_summary['booking_count'].sum()}</td>
                        </tr>
                    </tbody>
                </table>
                
                <div class="insight-box">
                    <h4>💡 Key Insight</h4>
                    <p>Peak booking months show <strong>{monthly_summary['booking_count'].max()} bookings</strong>, 
                    indicating consistent year-round demand for sound equipment rental services.</p>
                </div>
            </div>
            
            <!-- Q3: DJ Service Analysis -->
            <div class="section">
                <h2>🎧 Q3: DJ Service Adoption & Revenue</h2>
                <p style="margin-bottom: 20px;">Analysis of the optional DJ service and its contribution to overall business revenue.</p>
                
                <table>
                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th>Value</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Total Bookings</td>
                            <td>{dj_stats['total_bookings']}</td>
                        </tr>
                        <tr>
                            <td>Bookings with DJ Service</td>
                            <td>{dj_stats['dj_bookings']} ({dj_stats['dj_uptake_pct']}%)</td>
                        </tr>
                        <tr>
                            <td>DJ Service Revenue</td>
                            <td>UGX {dj_stats['dj_revenue']:,.0f}</td>
                        </tr>
                        <tr>
                            <td>Total Business Revenue</td>
                            <td>UGX {dj_stats['total_revenue']:,.0f}</td>
                        </tr>
                        <tr style="background: #f0f0f0; font-weight: bold;">
                            <td>DJ Revenue as % of Total</td>
                            <td>{dj_stats['dj_revenue_pct']}%</td>
                        </tr>
                    </tbody>
                </table>
                
                <div class="insight-box">
                    <h4>💡 Key Insight</h4>
                    <p>The DJ service has a <strong>{dj_stats['dj_uptake_pct']}% adoption rate</strong> and contributes 
                    <strong>{dj_stats['dj_revenue_pct']}%</strong> of total revenue. This add-on service is extremely valuable 
                    and should be prominently featured in marketing materials.</p>
                </div>
            </div>
            
            <!-- Recommendations -->
            <div class="section">
                <h2>🎯 Business Recommendations</h2>
                <div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
                    <ul style="list-style-position: inside; line-height: 2;">
                        <li><strong>Premium Package Focus:</strong> Invest in more premium equipment as it generates the highest revenue per booking</li>
                        <li><strong>DJ Service Promotion:</strong> With 74% uptake, continue highlighting DJ services in all package promotions</li>
                        <li><strong>Inventory Planning:</strong> Use monthly demand patterns to optimize equipment availability during peak months</li>
                        <li><strong>Package Bundling:</strong> Consider creating premium+DJ bundles at a slight discount to increase average order value</li>
                    </ul>
                </div>
            </div>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p><strong>SoundHire Interactive Analytics</strong> | Module 2: Data Analysis</p>
            <p>Built with Python, Pandas, Matplotlib & Chart.js</p>
        </div>
    </div>
    
    <script>
        // Initialize charts
        let revenueChart = null;
        let monthlyChart = null;
        
        // Initialize the dashboard
        document.addEventListener('DOMContentLoaded', function() {{
            createRevenueChart();
            applyFilters();
        }});
        
        // Create interactive revenue chart
        function createRevenueChart() {{
            const ctx = document.getElementById('revenueChart');
            if (!ctx) return;
            
            const data = calculatePackageRevenue(filteredBookings);
            
            if (revenueChart) {{
                revenueChart.destroy();
            }}
            
            revenueChart = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: data.packages,
                    datasets: [{{
                        label: 'Total Revenue (UGX)',
                        data: data.revenues,
                        backgroundColor: [
                            'rgba(26, 26, 26, 0.9)',
                            'rgba(45, 45, 45, 0.9)',
                            'rgba(74, 74, 74, 0.9)'
                        ],
                        borderColor: [
                            'rgba(0, 0, 0, 1)',
                            'rgba(45, 45, 45, 1)',
                            'rgba(74, 74, 74, 1)'
                        ],
                        borderWidth: 2
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            display: false
                        }},
                        title: {{
                            display: true,
                            text: 'Total Revenue by Package (Interactive)',
                            font: {{
                                size: 16,
                                weight: 'bold'
                            }}
                        }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    return 'Revenue: UGX ' + context.parsed.y.toLocaleString();
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        y: {{
                            beginAtZero: true,
                            ticks: {{
                                callback: function(value) {{
                                    return 'UGX ' + (value / 1000000).toFixed(1) + 'M';
                                }}
                            }}
                        }}
                    }},
                    onClick: (event, activeElements) => {{
                        if (activeElements.length > 0) {{
                            const index = activeElements[0].index;
                            const packageName = data.packages[index];
                            document.getElementById('packageFilter').value = packageName;
                            applyFilters();
                        }}
                    }}
                }}
            }});
        }}
        
        // Calculate package revenue from filtered data
        function calculatePackageRevenue(bookings) {{
            const packages = {{}};
            
            bookings.forEach(booking => {{
                if (booking.status.toLowerCase() === 'cancelled') return;
                
                const pkg = booking.package_name;
                const revenue = parseFloat(booking.package_price) + parseFloat(booking.dj_fee || 0);
                
                if (!packages[pkg]) {{
                    packages[pkg] = {{ revenue: 0, count: 0 }};
                }}
                packages[pkg].revenue += revenue;
                packages[pkg].count += 1;
            }});
            
            const sortedPackages = Object.entries(packages)
                .sort((a, b) => b[1].revenue - a[1].revenue);
            
            return {{
                packages: sortedPackages.map(p => p[0]),
                revenues: sortedPackages.map(p => p[1].revenue),
                counts: sortedPackages.map(p => p[1].count)
            }};
        }}
        
        // Apply filters to data
        function applyFilters() {{
            const packageFilter = document.getElementById('packageFilter').value;
            const djFilter = document.getElementById('djFilter').value;
            const monthFilter = document.getElementById('monthFilter').value;
            const statusFilter = document.getElementById('statusFilter').value;
            
            filteredBookings = allBookings.filter(booking => {{
                // Package filter
                if (packageFilter !== 'all' && booking.package_name !== packageFilter) {{
                    return false;
                }}
                
                // DJ filter
                if (djFilter !== 'all') {{
                    const hasDJ = booking.dj_included.toString().toLowerCase() === 'yes' || 
                                  booking.dj_included === 'true' || 
                                  booking.dj_included === true;
                    if (djFilter === 'yes' && !hasDJ) return false;
                    if (djFilter === 'no' && hasDJ) return false;
                }}
                
                // Month filter
                if (monthFilter !== 'all') {{
                    const bookingMonth = booking.event_date.substring(0, 7);
                    if (bookingMonth !== monthFilter) return false;
                }}
                
                // Status filter
                if (statusFilter !== 'all' && booking.status.toLowerCase() !== statusFilter) {{
                    return false;
                }}
                
                return true;
            }});
            
            // Update statistics
            updateStats();
            
            // Update charts
            createRevenueChart();
        }}
        
        // Update displayed statistics
        function updateStats() {{
            const confirmed = filteredBookings.filter(b => b.status.toLowerCase() === 'confirmed');
            const totalRevenue = confirmed.reduce((sum, b) => {{
                return sum + parseFloat(b.package_price) + parseFloat(b.dj_fee || 0);
            }}, 0);
            
            const avgRevenue = confirmed.length > 0 ? totalRevenue / confirmed.length : 0;
            
            document.getElementById('filteredCount').textContent = confirmed.length;
            document.getElementById('filteredRevenue').textContent = 'UGX ' + totalRevenue.toLocaleString('en-US', {{maximumFractionDigits: 0}});
            document.getElementById('filteredAvg').textContent = 'UGX ' + avgRevenue.toLocaleString('en-US', {{maximumFractionDigits: 0}});
        }}
        
        // Reset all filters
        function resetFilters() {{
            document.getElementById('packageFilter').value = 'all';
            document.getElementById('djFilter').value = 'all';
            document.getElementById('monthFilter').value = 'all';
            document.getElementById('statusFilter').value = 'all';
            applyFilters();
        }}
        
        // Export filtered data to CSV
        function exportData() {{
            const confirmed = filteredBookings.filter(b => b.status.toLowerCase() === 'confirmed');
            
            if (confirmed.length === 0) {{
                alert('No data to export with current filters');
                return;
            }}
            
            let csv = 'Booking ID,Event Date,Package Name,Package Price,DJ Included,DJ Fee,Status,Total Revenue\\n';
            
            confirmed.forEach(booking => {{
                const total = parseFloat(booking.package_price) + parseFloat(booking.dj_fee || 0);
                csv += `${{booking.booking_id}},${{booking.event_date}},${{booking.package_name}},${{booking.package_price}},${{booking.dj_included}},${{booking.dj_fee || 0}},${{booking.status}},${{total}}\\n`;
            }});
            
            const blob = new Blob([csv], {{ type: 'text/csv' }});
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'soundhire_filtered_bookings.csv';
            a.click();
            window.URL.revokeObjectURL(url);
        }}
        
        // Sort table functionality
        function sortTable(tableId, columnIndex) {{
            const table = document.getElementById(tableId);
            if (!table) return;
            
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr')).filter(r => !r.querySelector('td[colspan]'));
            
            rows.sort((a, b) => {{
                const aVal = a.cells[columnIndex].textContent.replace(/[^0-9.-]/g, '');
                const bVal = b.cells[columnIndex].textContent.replace(/[^0-9.-]/g, '');
                return parseFloat(bVal) - parseFloat(aVal);
            }});
            
            rows.forEach(row => tbody.appendChild(row));
        }}
    </script>
</body>
</html>
    """
    
    # Save the HTML file
    output_path = output_dir / "dashboard.html"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return output_path
