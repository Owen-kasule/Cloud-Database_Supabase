# Overview

As a software engineer, I wanted to deepen my understanding of data analysis and visualization techniques by building a real-world business intelligence system. This project analyzes booking data for SoundHire, a sound equipment rental business, to extract actionable insights that drive business decisions. I chose this project to learn how to transform raw transactional data into meaningful visualizations and interactive dashboards that non-technical stakeholders can use independently.

The dataset consists of 52 booking records from a sound equipment rental business operating in Uganda. The data includes booking information such as event dates, package types (Basic, Standard, Premium), pricing in UGX (Ugandan Shillings), DJ service add-ons, and booking status. The dataset was created to represent realistic rental business scenarios with seasonal variations, customer preferences, and service adoption patterns. You can view the data structure in the `data/bookings.csv` file in this repository.

I wrote this software to develop three core competencies: (1) data cleaning and validation with pandas, (2) statistical analysis and aggregation techniques, and (3) creating interactive web-based dashboards using Chart.js. The goal was to build a system that automatically analyzes booking patterns, identifies revenue drivers, and presents insights through an interactive interface that allows users to filter data in real-time without writing any code.

[Software Demo Video](http://youtube.link.goes.here)

# Data Analysis Results

This analysis answers three critical business questions that help SoundHire optimize their operations and maximize revenue:

## Question 1: Which packages generate the most revenue?

**Analysis Method:** Group bookings by package type, calculate total revenue (package_price + dj_fee), compute average revenue per booking, and sort by total revenue descending.

**Answer:**
- **Premium Sound Package**: UGX 30,900,000 (53.4% of total revenue) from 17 bookings
- **Standard Sound Package**: UGX 19,300,000 (33.3% of total revenue) from 17 bookings  
- **Basic Sound Package**: UGX 7,700,000 (13.3% of total revenue) from 16 bookings

The Premium package generates the most revenue despite being the most expensive option, with an average booking value of UGX 1,817,647. This indicates strong customer demand for high-quality equipment packages and suggests the business should prioritize maintaining premium inventory.

## Question 2: Which months have the most bookings?

**Analysis Method:** Extract year-month from event dates, count bookings per month, and identify peak booking periods to understand seasonal demand patterns.

**Answer:**
- **Peak months**: March, April, July, and September each had 5 bookings (highest volume)
- **Consistent months**: All other months maintained 3-4 bookings
- **Total confirmed bookings**: 50 across 12 months (average 4.2 per month)

The relatively even distribution across all months indicates year-round demand with no extreme seasonality. This suggests stable inventory needs and consistent staffing requirements, making operations more predictable for the business.

## Question 3: How often do customers add the DJ service, and what revenue does it generate?

**Analysis Method:** Calculate DJ adoption rate (bookings with DJ / total bookings), sum DJ-specific revenue, and compare to total business revenue to understand add-on service performance.

**Answer:**
- **DJ Uptake Rate**: 74% (37 out of 50 confirmed bookings included DJ service)
- **DJ Revenue**: UGX 20,350,000 (35.1% of total business revenue)
- **Bookings without DJ**: Only 13 bookings (26%) opted out of DJ service

The DJ service shows exceptionally high adoption with nearly 3 out of 4 customers choosing to add it. This add-on service contributes over one-third of total revenue, making it a critical revenue driver. The strong correlation between premium packages and DJ service suggests bundling strategies could further increase average booking values.

# Development Environment

This project was developed using **Python 3.14** with the following development tools and libraries:

**Development Tools:**
- **Visual Studio Code** - Code editor for Python development
- **Git** - Version control for tracking code changes
- **Web Browser** - Testing the interactive HTML dashboard

**Python Libraries:**
- **pandas 2.3.3** - Data manipulation, cleaning, grouping, and aggregation
- **matplotlib 3.10.7** - Creating static PNG charts for reports
- **Chart.js 4.4.0** - Interactive JavaScript charts embedded in the HTML dashboard (loaded via CDN)

The project consists of two main Python files: `analysis/bookings_analysis.py` handles data loading, cleaning, and statistical analysis with pandas, while `analysis/dashboard.py` generates the interactive HTML dashboard with embedded JavaScript for filtering and Chart.js visualizations.

# Useful Websites

* [Pandas Documentation](https://pandas.pydata.org/docs/) - Comprehensive guide for data manipulation with pandas
* [Matplotlib Gallery](https://matplotlib.org/stable/gallery/index.html) - Examples of different chart types and visualization styles
* [Chart.js Documentation](https://www.chartjs.org/docs/latest/) - Interactive JavaScript charts for web dashboards
* [Python CSV Module](https://docs.python.org/3/library/csv.html) - Reading and writing CSV files in Python
* [MDN Web Docs](https://developer.mozilla.org/en-US/) - HTML, CSS, and JavaScript reference for web development
* [Stack Overflow - Python](https://stackoverflow.com/questions/tagged/python) - Community Q&A for Python programming issues
* [Real Python Tutorials](https://realpython.com/) - In-depth tutorials on Python data analysis and visualization

# Future Work

* Add predictive analytics to forecast booking demand for upcoming months using time-series machine learning models
* Implement customer segmentation analysis to identify high-value customer groups and personalize marketing strategies
* Create additional chart types such as pie charts for package distribution and line graphs for revenue trends over time
* Integrate with a SQL database to replace CSV files and enable real-time data updates from the booking system
* Build a RESTful API to allow other applications to query booking analytics programmatically
* Add user authentication to create a multi-tenant dashboard where different staff members can view personalized reports
* Implement automated email reports that send weekly or monthly PDF summaries to management
* Create a mobile app version using React Native for on-the-go access to booking analytics
* Add geospatial analysis to visualize booking patterns across different regions if location data becomes available
* Implement A/B testing framework to analyze the impact of different pricing strategies on booking conversion rates
