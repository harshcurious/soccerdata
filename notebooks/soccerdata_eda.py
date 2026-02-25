# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.19.10",
#     "soccerdata",
#     "pandas",
#     "pyzmq>=27.1.0",
# ]
# ///

import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import soccerdata as sd

    return mo, sd


@app.cell
def _(mo):
    mo.md("""
    # SoccerData Exploration

    This notebook uses the `soccerdata` package to fetch and explore football data.
    """)
    return


@app.cell
def _(mo, sd):
    mo.md(f"Using soccerdata version: `{sd.__version__}`")
    return


@app.cell
def _(mo, sd):
    with mo.status.spinner("Fetching data from Understat..."):
        # Fetch data for Premier League
        understat = sd.Understat(leagues="ENG-Premier League", seasons="2024")
        schedule = understat.read_schedule()
    schedule_table = mo.ui.table(
        schedule.reset_index(), selection="single", pagination=True
    )
    return (schedule_table,)


@app.cell
def _(mo, schedule_table):
    mo.vstack([mo.md("### Premier League 2024/25 Schedule"), schedule_table])
    return


if __name__ == "__main__":
    app.run()
