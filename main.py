# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from datetime import datetime, timedelta
# import random
# import pandas as pd

# app = FastAPI()

# # Allow React frontend
# origins = ["http://localhost:3000"]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Mock companies
# companies = [
#     {"symbol": "INFY", "name": "Infosys"},
#     {"symbol": "TCS", "name": "Tata Consultancy Services"},
#     {"symbol": "RELIANCE", "name": "Reliance Industries"},
    
# ]

# @app.get("/companies")
# def get_companies():
#     return companies

# @app.get("/data/{symbol}")
# def get_stock_data(symbol: str):
#     today = datetime.today()
#     data = []

#     for i in range(365):
#         date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
#         open_price = round(1000 + random.randint(-50, 50), 2)
#         close_price = round(open_price + random.randint(-20, 20), 2)
#         volume = random.randint(100000, 500000)   # Mock volume data
#         data.append({"date": date, "open": open_price, "close": close_price, "volume": volume})


#     df = pd.DataFrame(data)
#     df['daily_return'] = (df['close'] - df['open']) / df['open']
#     df['7d_ma'] = df['close'].rolling(window=7).mean()

#     high_52 = df['close'].max()
#     low_52 = df['close'].min()

#     last_30 = df.head(30)

#     chart_data = [
#         {
#             "date": str(row["date"]),
#             "price": float(row["close"]),
#             "daily_return": float(row["daily_return"]) if not pd.isna(row["daily_return"]) else None,
#             "7d_ma": float(row["7d_ma"]) if not pd.isna(row["7d_ma"]) else None
#         }
#         for index, row in last_30.iterrows()
#     ]

#     summary = {
#         "52_week_high": float(high_52),
#         "52_week_low": float(low_52),
#         "average_close": float(df['close'].mean())
#     }

#     return {"symbol": symbol, "chart_data": chart_data, "summary": summary}

# @app.get("/news/{symbol}")
# def get_stock_news(symbol: str):
#     sample_news = [
#         {
#             "title": f"{symbol} Announces Quarterly Results",
#             "source": "Economic Times",
#             "time": "2 hours ago"
#         },
#         {
#             "title": f"{symbol} Signs New Partnership Deal",
#             "source": "MoneyControl",
#             "time": "6 hours ago"
#         },
#         {
#             "title": f"Market Experts Discuss Future of {symbol}",
#             "source": "Business Standard",
#             "time": "1 day ago"
#         }
#     ]
#     return {"symbol": symbol, "news": sample_news}
# @app.get("/stock/{symbol}")
# def get_stock(symbol: str):
#     df = get_stock_data(symbol)

#     # Convert to list of dict for frontend
#     data = df.to_dict(orient="records")

#     # Calculate price change
#     latest = df.iloc[-1]
#     previous = df.iloc[-2]
#     change = latest['close'] - previous['close']
#     percent_change = (change / previous['close']) * 100

#     return {
#         "symbol": symbol,
#         "data": data,
#         "latest_price": latest['close'],
#         "change": round(change, 2),
#         "percent_change": round(percent_change, 2)
#     }


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import pandas as pd
import yfinance as yf

app = FastAPI()

# Allow React frontend
origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Companies
companies = [
    {"symbol": "INFY", "name": "Infosys"},
    {"symbol": "TCS", "name": "Tata Consultancy Services"},
    {"symbol": "RELIANCE", "name": "Reliance Industries"},
]

@app.get("/companies")
def get_companies():
    return companies

@app.get("/data/{symbol}")
def get_stock_data(symbol: str):
    # NSE symbols require .NS
    symbol_nse = f"{symbol}.NS"
    stock = yf.Ticker(symbol_nse)

    # Get 1 year historical data
    df = stock.history(period="1y")
    if df.empty:
        return {"symbol": symbol, "chart_data": [], "summary": {}}

    df = df.reset_index()
    df['date'] = df['Date'].dt.strftime("%Y-%m-%d")
    df['7d_ma'] = df['Close'].rolling(7).mean()
    df['daily_return'] = (df['Close'] - df['Open']) / df['Open']

    high_52 = df['Close'].max()
    low_52 = df['Close'].min()
    last_30 = df.tail(30)

    chart_data = [
        {
            "date": row["date"],
            "price": float(row["Close"]),
            "open": float(row["Open"]),
            "close": float(row["Close"]),
            "daily_return": float(row["daily_return"]),
            "7d_ma": float(row["7d_ma"]) if pd.notna(row["7d_ma"]) else None,
            "volume": int(row["Volume"])
        }
        for _, row in last_30.iterrows()
    ]

    summary = {
        "52_week_high": float(high_52),
        "52_week_low": float(low_52),
        "average_close": float(df['Close'].mean())
    }

    return {"symbol": symbol, "chart_data": chart_data, "summary": summary}

@app.get("/news/{symbol}")
def get_stock_news(symbol: str):
    sample_news = [
        {
            "title": f"{symbol} Announces Quarterly Results",
            "source": "Economic Times",
            "time": "2 hours ago"
        },
        {
            "title": f"{symbol} Signs New Partnership Deal",
            "source": "MoneyControl",
            "time": "6 hours ago"
        },
        {
            "title": f"Market Experts Discuss Future of {symbol}",
            "source": "Business Standard",
            "time": "1 day ago"
        }
    ]
    return {"symbol": symbol, "news": sample_news}

@app.get("/stock/{symbol}")
def get_stock(symbol: str):
    data_resp = get_stock_data(symbol)
    data = data_resp["chart_data"]

    if not data:
        return {"symbol": symbol, "data": [], "latest_price": None, "change": None, "percent_change": None}

    latest = data[-1]
    previous = data[-2] if len(data) > 1 else latest
    change = latest["close"] - previous["close"]
    percent_change = (change / previous["close"]) * 100 if previous["close"] != 0 else 0

    return {
        "symbol": symbol,
        "data": data,
        "latest_price": latest["close"],
        "change": round(change, 2),
        "percent_change": round(percent_change, 2)
    }

