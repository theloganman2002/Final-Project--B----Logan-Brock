# Summit & Stream Dashboard - Logan Brock

A finished Streamlit dashboard for the course dashboard project.

## What it does
The app functions as a hub for various visualizations of a large synthetic dataset, designed to help regional sales managers explore sales performance and customer data.
The filters, found in a togglable tab in the top left, allow for interactive live adjustments to what data is being visualized in each chart.
All charts and KPIs update live, simultaneously, based on slicers that drive the filters' functionality.
The filters can be reset by clicking or tapping the 'Reset filters' button at the bottom of the filters tab.
There are three main tabs in the center: 'Overview', 'Customers', and 'Data table'.
The 'Overview' tab displays four charts: a bar chart, a stacked column chart, a trend line chart, and a choropleth map chart.
The 'Customers' tab displays a scatterplot chart which responds to the Region and Customer Segment filters independently of the other transaction-based filters.
The 'Data table' tab displays the filtered transaction data and allows the user to independently choose which columns are displayed.
After filtering the data table, the resulting table can be exported via the 'Download as CSV' button.

## Dashboard preview:
![default Overview tab at a glance](image.png)

## How to run it
Install the required packages:

python -m pip install -r dashboard\requirements.txt

Then run the dashboard:

streamlit run dashboard\app.py

(The app opens at http://localhost:8501. Stop it with Ctrl + C.)

## Files
- `app.py` - the dashboard (start here)
- `requirements.txt` - prerequisite packages
- `data/DataViz_Midterm_Synthetic_Dataset.xlsx` - the dataset (do not edit)

## Limitations
Filters in the 'Overview' tab affect all linked transaction-based visualizations simultaneously.
Therefore, individual Overview charts cannot currently be filtered independently.
The 'Reset filters' does not update the filter labels visually to match the reset that occurred on the backend, which may cause confusion.

(add screenshots)