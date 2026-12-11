Logan Brock

Devlog 12/6/2026

*Unzipped the starter kit file into a new project folder.
*Created the devlog.md file and report folder inside of the
project folder.
*Ran the terminal commands to install the necessary
python packages.
*Had an issue where files weren't being seen by the terminal.
*To solve the issue I had to adjust file paths due to '.venv'
installing outside of the dashboard_starter_kit folder.

Devlog 12/7/2026

*Added descriptive comments above each major code 
block while reading the cheat sheet.
*Performed an in-person progress check-in for class attendance.
*Added bar chart starter to dashboard.
*Added customer scatterplot starter to dashboard.
*Added choropleth map starter to dashboard.
*Wired customer scatterplot into the 'Customers' tab.
*Wired bar chart and choropleth map into the 'Overview' tab.
*Added the customer segment filter to the reset function.
*Moved the reset button to be drawn after the customer segment filter.
*Began experimenting with a new layout for the 
'Overview' tab using the grid layout.
https://docs.streamlit.io/develop/api-reference/layout/st.grid
*Spent a long while tweaking the grid until I achieved 
the final result through trial and error.
*Adjusted the color, thickness, and annotation 
of the 'Overall Average' dashed line in the bar chart, as well as it's title,
for better adherence to Gestalt principles and improved clarity.
*Changed the color sequence of the customer scatterplot
to improve contrast and visual distinction between segments.
https://docs.streamlit.io/develop/api-reference/charts/st.scatter_chart
*Moved scatterplot disclaimer caption into the grid cell.

Devlog 12/8/2026

*Rewrote the README to reflect the uniqueness of my dashboard.
*Changed legend configuration on the stacked column chart and customer scatterplot chart to decrease visual clutter and improve readability.
https://plotly.com/python/legend/#legend-positioning
*Added screenshot of dashboard to README.
*Changed folder name from 'dashboard_starter_kit' to 'dashboard'.
*Tested a fresh clone from GitHub, success!
*Added a slicer for subcategory.
*Added a filter_map function that returns a dictionary that is used by
the updated reset_filters function for intended reset behavior.
*Moved reset filter button to be drawn before warning message.
*Moved customer segment filter to be drawn before reset button.