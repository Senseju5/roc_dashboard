
import pandas as pd
import dash_bootstrap_components as dbc
import dash
from dash import Dash, html, Input, Output, dash_table, dcc, callback
from dash.dash_table.Format import Format, Group
import plotly.express as px
import datetime as dt


dash.register_page(__name__)


# Load player scores
df = pd.read_csv("assets/ROC_player_scores.csv", thousands=',')

df.date = pd.to_datetime(
    df['date'],
    format="%m/%d/%y"
).dt.date

col_names = [
    'Date', 'Player', 'Rank', 'Total', 'RP Spent',
    'Battles', 'Negotiations', 'Traded Goods',
    'Wonder Orbs', 'Activity Points', 'Events',
    'Compass Donations', 'TH Encounters'
]

df.columns = col_names


# Identify latest and previous snapshots
max_date = df.Date.max()

max_df = (
    df.loc[df.Date == max_date]
    .set_index('Player')
    .drop("Date", axis=1)
)

remaining = df.loc[df.Date != max_date]

second_df = (
    remaining.loc[remaining.Date == remaining.Date.max()]
    .set_index('Player')
    .drop("Date", axis=1)
)

# Calculate differences between snapshots
diff_df = max_df - second_df


# Calculate rewards
def reward_df(score):

    # Exclude players without a valid weekly difference
    valid_scores = diff_df[[score]].dropna()

    # Find the five highest distinct score values
    top_scores = valid_scores[score].nlargest(5).unique()

    # Keep players matching those scores
    reward = (
        valid_scores.loc[valid_scores[score].isin(top_scores)]
        .sort_values(score, ascending=False)
        .reset_index()
    )

    # Calculate ranking (ties receive the same position)
    reward['Place'] = (
        reward[score]
        .rank(method='dense', ascending=False)
        .astype(int)
    )

    return reward


# Generate reward DataFrames
rp_reward = reward_df("RP Spent")
orb_reward = reward_df("Wonder Orbs")
activity_reward = reward_df("Activity Points")


# Generate copy-friendly reward text
def results(df, score):

    text_results = [f"{score}:", html.Br()]

    for _, row in df.iterrows():

        text_results.append(
            f"{int(row['Place'])} - {row['Player']} - {int(row[score])}"
        )

        text_results.append(html.Br())

    return text_results


# Page layout
layout = html.Div([

    html.H1(f"Rewards for {max_date.strftime('%m/%d/%Y')}"),

    html.P(
        'Below are the winners of the RagnOroCk Player Profile Rewards '
        'for the current week. There is a section of text for easy '
        'copying for announcements in Discord.'
    ),

    dbc.Row([

        dbc.Col(
            dbc.Card([
                dbc.CardHeader("RP Spent"),
                dbc.CardBody([
                    dbc.Table.from_dataframe(
                        rp_reward,
                        bordered=True,
                        hover=True
                    )
                ])
            ], outline=True),
            width="auto",
        ),

        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Wonder Orbs"),
                dbc.CardBody([
                    dbc.Table.from_dataframe(
                        orb_reward,
                        bordered=True,
                        hover=True
                    )
                ])
            ], outline=True),
            width="auto",
        ),

        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Activity Points"),
                dbc.CardBody([
                    dbc.Table.from_dataframe(
                        activity_reward,
                        bordered=True,
                        hover=True
                    )
                ])
            ], outline=True),
            width="auto",
        )

    ]),

    dbc.Row([html.Br()]),

    dbc.Row([
        html.P([

            f"For the week of {max_date.strftime('%m/%d/%Y')}, "
            "the results are:",

            html.Br(),
            html.Br(),

            *results(orb_reward, "Wonder Orbs"),

            html.Br(),

            *results(activity_reward, "Activity Points"),

            html.Br(),

            *results(rp_reward, "RP Spent")

        ])
    ])

],
style={
    'marginBottom': 50,
    'marginTop': 25,
    'marginLeft': 25,
    'marginRight': 25
})
