# Stock Dashboard Backend

This is the backend for the Stock Dashboard application, built with FastAPI.  
It provides mock stock data, summaries, and news for companies.

## Features

- `/companies` → Returns list of companies
- `/data/{symbol}` → Returns mock stock prices and 7-day moving average
- `/news/{symbol}` → Returns mock news articles for a stock
- `/stock/{symbol}` → Returns latest stock data, price change, and percent change

## Tech Stack

- Python 3.11+
- FastAPI
- Pandas
- Uvicorn (ASGI server)
- CORS enabled for frontend integration

## Installation

```bash
git clone https://github.com/CHANDAN-M-J/stock-dashbaord-backend.git
cd stock-dashboard-backend
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
pip install -r requirements.txt
