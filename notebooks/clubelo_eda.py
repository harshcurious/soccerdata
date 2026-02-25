# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.19.10",
#     "soccerdata",
#     "pandas",
#     "plotly",
#     "pyzmq>=27.1.0",
# ]
# ///

import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.express as px
    import soccerdata as sd

    return mo, pd, px, sd


@app.cell
def _(mo):
    mo.md("""
    # ClubElo Data Exploration

    This notebook explores the ClubElo ratings using the `soccerdata` package.
    """)
    return


@app.cell
def _(mo, sd):
    mo.md(f"""
    Using soccerdata version: `{sd.__version__}`
    """)
    return


@app.cell
def _(mo, sd):
    with mo.status.spinner("Fetching today's ClubElo ratings..."):
        clubelo = sd.ClubElo()
        # By default read_by_date() without arguments gets today's scores
        elo_today = clubelo.read_by_date()
    return clubelo, elo_today


@app.cell
def _(elo_today, mo):
    elo_table = mo.ui.table(
        elo_today.reset_index(), selection="single", pagination=True
    )
    return (elo_table,)


@app.cell
def _(elo_table, mo):
    mo.vstack([mo.md("### Current ClubElo Ratings"), elo_table])
    return


@app.cell
def _(mo):
    team_input = mo.ui.text(
        label="Enter Team Name (e.g., 'Real Madrid')", value="Real Madrid"
    )
    return (team_input,)


@app.cell
def _(mo, team_input):
    mo.vstack([mo.md("### Team Rating History"), team_input])
    return


@app.cell
def _(clubelo, mo, team_input):
    try:
        if team_input.value:
            with mo.status.spinner(f"Fetching history for {team_input.value}..."):
                history = clubelo.read_team_history(team_input.value)

            # Show the history in a table
            history_table = mo.ui.table(history.reset_index(), pagination=True)
            output = mo.vstack(
                [mo.md(f"#### History for {team_input.value}"), history_table]
            )
        else:
            output = mo.md("Please enter a team name.")
    except Exception as e:
        output = mo.md(f"**Error fetching history:** {str(e)}")

    output
    return


@app.cell
def _(mo):
    generate_btn = mo.ui.button(
        label="Generate Top 10 Animation (1990-Present)", kind="success"
    )
    return (generate_btn,)


@app.cell
def _(generate_btn, mo):
    btn_view = mo.vstack([mo.md("### Historical Top 10 Teams"), generate_btn])
    btn_view
    return


@app.cell
def _(clubelo, generate_btn, mo, pd, px):
    animation_view = mo.md(
        "Click the button above to fetch data and generate the animation. This may take several minutes the first time as it downloads historical data."
    )

    if generate_btn.value:
        with mo.status.spinner("Fetching historical data...") as spinner:
            dates = pd.date_range(start="1990-07-31", end=pd.Timestamp.now(), freq="ME")
            all_top10 = []

            for i, date in enumerate(dates):
                spinner.update(
                    title=f"Fetching data for {date.strftime('%Y-%m')} ({i + 1}/{len(dates)})..."
                )
                try:
                    df = clubelo.read_by_date(date)
                    top10 = df.nlargest(10, "elo").copy()
                    top10["Date"] = date.strftime("%Y-%m")
                    top10["Rank"] = range(1, 11)
                    top10 = top10.reset_index()[["team", "elo", "Date", "Rank"]]
                    all_top10.append(top10)
                except Exception:
                    pass

            if all_top10:
                spinner.update(title="Generating animation...")
                combined_df = pd.concat(all_top10, ignore_index=True)

                fig = px.bar(
                    combined_df,
                    x="elo",
                    y="Rank",
                    color="team",
                    animation_frame="Date",
                    animation_group="team",
                    orientation="h",
                    range_x=[
                        combined_df["elo"].min() - 50,
                        combined_df["elo"].max() + 50,
                    ],
                    range_y=[10.5, 0.5],
                    title="Top 10 Teams by Elo (1990 - Present)",
                    text="team",
                )

                fig.update_layout(
                    showlegend=False,
                    yaxis=dict(
                        tickmode="array",
                        tickvals=list(range(1, 11)),
                        ticktext=[str(i) for i in range(1, 11)],
                    ),
                    updatemenus=[
                        dict(
                            type="buttons",
                            buttons=[
                                dict(
                                    label="Play",
                                    method="animate",
                                    args=[
                                        None,
                                        {
                                            "frame": {"duration": 200, "redraw": True},
                                            "fromcurrent": True,
                                        },
                                    ],
                                )
                            ],
                        )
                    ],
                )

                animation_view = mo.ui.plotly(fig)
            else:
                animation_view = mo.md("Failed to fetch historical data.")

    animation_view
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
