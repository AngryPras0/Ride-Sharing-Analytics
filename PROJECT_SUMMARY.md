# Ride-sharing analytics — project at a glance

**Portfolio project by Prashant Tailor | Excel · SQL · Python · Power BI**

## The business question

How can a ride-sharing company understand its performance, improve ride completion, monitor payments and provide better customer support? This project turns raw ride, driver, payment and support records into a clear picture of business activity.

## Results at a glance

| **5,200** | **90.19%** | **95.86%** | **23.75%** |
| :---: | :---: | :---: | :---: |
| Recorded rides | Ride completion rate (4,690 rides) | Payment success rate (2,109 of 2,200 transactions) | Unresolved support tickets (57 of 240) |

## What the analysis found — and what a business could do

| Finding | Recommended action |
| --- | --- |
| 354 rides were cancelled. | Track cancellation patterns by city and service type, then investigate causes. |
| Bangalore had the most completed rides (824), while Delhi led completed base fare. | Compare demand and fare patterns before making decisions about driver allocation. |
| 57 customer support tickets remained unresolved. | Prioritize outstanding tickets and monitor resolution rates. |
| Some customer records were duplicated or could not be matched; some event dates and ticket identities were inconsistent. | Fix record matching and event quality before relying on customer-level or payment-to-ride analysis. |

## Dashboard preview

![Ride overview showing ride activity and business metrics](dashboards/screenshots/overview.jpeg)

*Preview of the standalone HTML dashboard. No Power BI installation is needed to view this image.*

## How the project was completed

- **Excel:** organized and explored the data using summaries and pivot tables.
- **SQL and Python:** analysed business questions, checked data quality and verified key figures.
- **Power BI:** developed an eight-page report covering rides, drivers, payments, customer support and data quality.

**Business value:** The project shows how raw data can support better operational decisions, while recognizing when data quality limits confident conclusions.

[Read the full analysis report (PDF)](reports/Final_Analytics_Report.pdf) · [Explore the interactive dashboard (download and open locally)](dashboards/Ride_Overview.html) · [View the full project and technical details](README.md)

> **Context:** This is an educational portfolio project using synthetic practice data, not actual company performance. The findings describe the supplied sample; proposed actions are recommendations, not measured business improvements. Payment success refers to payment transactions, not the proportion of rides paid.
