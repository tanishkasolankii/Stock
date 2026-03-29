import yfinance as yf
import pandas as pd
import numpy as np
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Company, StockPrice
from datetime import datetime, timedelta

# Default companies to seed
SEED_COMPANIES = [
    {"symbol": "INFY.NS", "name": "Infosys Limited", "sector": "Technology"},
    {"symbol": "TCS.NS", "name": "Tata Consultancy Services Limited", "sector": "Technology"},
    {"symbol": "RELIANCE.NS", "name": "Reliance Industries Limited", "sector": "Energy"},
    {"symbol": "AAPL", "name": "Apple Inc.", "sector": "Technology"},
    {"symbol": "TSLA", "name": "Tesla, Inc.", "sector": "Automotive"}
]

async def seed_companies(session: AsyncSession):
    for comp in SEED_COMPANIES:
        result = await session.execute(select(Company).where(Company.symbol == comp["symbol"]))
        existing = result.scalar_one_or_none()
        if not existing:
            new_company = Company(**comp)
            session.add(new_company)
    await session.commit()

def calculate_metrics(df: pd.DataFrame) -> pd.DataFrame:
    # Daily Return = (Close - Open) / Open
    df['daily_return'] = (df['Close'] - df['Open']) / df['Open']

    # 7-day Moving Average (Close)
    df['ma_7'] = df['Close'].rolling(window=7, min_periods=1).mean()

    # 52-week High/Low (computed over trailing 365 days)
    # yfinance indices are tz-aware or tz-naive datetimes, we use rolling over 365 days
    df = df.sort_index()
    # It requires datetime index
    df['high_52'] = df['High'].rolling(window='365D', min_periods=1).max()
    df['low_52'] = df['Low'].rolling(window='365D', min_periods=1).min()
    
    # Handle NaN values explicitly (fillna with None, allowing sqlalchemy to insert NULL)
    df = df.replace({np.nan: None})
    return df

async def fetch_and_store_stock_data(session: AsyncSession, symbol: str, period: str = "1y"):
    ticker = yf.Ticker(symbol)
    
    # Run yfinance blocking call in a thread
    df = await asyncio.to_thread(ticker.history, period=period)
    
    if df.empty:
        return
        
    df.index = df.index.tz_localize(None) # Remove timezone info so it works nicely with standard dates
    df = calculate_metrics(df)
    
    # Fetch existing dates to avoid duplicate inserts
    stmt = select(StockPrice.date).where(StockPrice.symbol == symbol)
    result = await session.execute(stmt)
    existing_dates = set([row[0] for row in result.all()])
    
    # Batch create objects
    price_objects = []
    for date_obj, row in df.iterrows():
        # Convert pandas timestamp to python date
        py_date = date_obj.date()
        if py_date in existing_dates:
            continue
            
        sp = StockPrice(
            symbol=symbol,
            date=py_date,
            open=row.get('Open'),
            high=row.get('High'),
            low=row.get('Low'),
            close=row.get('Close'),
            volume=row.get('Volume', 0),
            daily_return=row.get('daily_return'),
            ma_7=row.get('ma_7'),
            high_52=row.get('high_52'),
            low_52=row.get('low_52')
        )
        price_objects.append(sp)
    
    if price_objects:
        session.add_all(price_objects)
        await session.commit()

async def ingest_all_data(session: AsyncSession):
    await seed_companies(session)
    for comp in SEED_COMPANIES:
        await fetch_and_store_stock_data(session, comp["symbol"])
