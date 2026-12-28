# AI Data Analyst Agent

Ask business questions in plain English and get verified answers, the SQL behind them, a result table and a chart.

![Architecture](docs/architecture.png)

## What it does

- Reads the database schema before writing SQL
- Converts a question into one SQLite `SELECT` query
- Blocks write operations and opens the database in read-only mode
- Repairs a failed query once using the database error
- Answers only from the query result
- Shows the answer, table, chart and SQL for verification
- Accepts an optional CSV upload and analyses it as a temporary table

## Stack

Python, Google Gemini, SQLite, Pandas, Plotly and Gradio.

## Run locally

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python src/database.py
python app.py
```

Create a local `.env` file from `.env.example` and add your Gemini API key. Never commit `.env`.

## Example questions

- Which city generated the highest revenue?
- Show the top 5 products by revenue
- Which sales channel performed best?
- Show monthly revenue for 2026

## Safety

Only one `SELECT` statement is accepted. Keywords such as `DELETE`, `UPDATE`, `DROP` and `ALTER` are blocked, and SQLite is opened with `mode=ro`. For a company database, use a dedicated read-only database user and keep credentials in a secret manager.

## Project structure

```text
app.py
src/agent.py
src/tools.py
src/database.py
data/sample_sales.csv
docs/architecture.png
```
