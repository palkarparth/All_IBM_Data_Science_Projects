# Import libraries
from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import pandas as pd

# Load your dataset
data = pd.read_csv("historical_automobile_sales.csv")

# Initialize Dash app BEFORE using any callbacks
app = Dash(__name__)

# Layout of the app
app.layout = html.Div([
    html.H1("Automobile Sales Dashboard", style={'textAlign': 'center'}),

    # Dropdown for statistics selection
    dcc.Dropdown(
        id='dropdown-statistics',
        options=[
            {'label': 'Recession Period Statistics', 'value': 'Recession Period Statistics'},
            {'label': 'Yearly Statistics', 'value': 'Yearly Statistics'}
        ],
        value='Recession Period Statistics',
        placeholder='Select a report type'
    ),

    # Dropdown for year selection
    dcc.Dropdown(
        id='select-year',
        options=[{'label': i, 'value': i} for i in data['Year'].unique()],
        value=data['Year'].min(),
        placeholder='Select year',
        disabled=True
    ),

    html.Div(id='output-container')
])

# ----------------- Callbacks Section -----------------

# 1️⃣ Enable/disable input container
@app.callback(
    Output('select-year', 'disabled'),
    Input('dropdown-statistics', 'value')
)
def update_input_container(selected_statistics):
    if selected_statistics == 'Yearly Statistics':
        return False
    else:
        return True


# 2️⃣ Create graphs for Recession Report Statistics
@app.callback(
    Output('output-container', 'children'),
    [Input('select-year', 'value'),
     Input('dropdown-statistics', 'value')]
)
def update_output_container(input_year, selected_statistics):
    if selected_statistics == 'Recession Period Statistics':
        # Filter data for recession period
        recession_data = data[data['Recession'] == 1]

        # Plot 1: Line chart - sales trend during recession
        yearly_rec = recession_data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        R_chart1 = dcc.Graph(
            figure=px.line(yearly_rec, x='Year', y='Automobile_Sales',
                           title='Average Automobile Sales During Recession')
        )

        # Plot 2: Bar chart - average sales by vehicle type
        avg_sales = recession_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        R_chart2 = dcc.Graph(
            figure=px.bar(avg_sales, x='Vehicle_Type', y='Automobile_Sales',
                          title='Average Vehicles Sold by Type During Recession')
        )

        # Plot 3: Pie chart - expenditure share by vehicle type
        exp_rec = recession_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        R_chart3 = dcc.Graph(
            figure=px.pie(exp_rec, values='Advertising_Expenditure', names='Vehicle_Type',
                          title='Advertising Expenditure Share by Vehicle Type')
        )

        # Plot 4: Bar chart - unemployment rate effect
        unemp_rec = recession_data.groupby('Vehicle_Type')['unemployment_rate'].mean().reset_index()
        R_chart4 = dcc.Graph(
            figure=px.bar(unemp_rec, x='Vehicle_Type', y='unemployment_rate',
                          title='Effect of Unemployment Rate on Vehicle Type')
        )

        return [
            html.Div(className='chart-item', children=[html.Div(children=R_chart1), html.Div(children=R_chart2)]),
            html.Div(className='chart-item', children=[html.Div(children=R_chart3), html.Div(children=R_chart4)])
        ]

    else:
        return [html.H4("Please select 'Recession Period Statistics' to view the report.")]


# Run the app
if __name__ == '__main__':
    app.run(debug=True)
