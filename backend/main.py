from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
import math
import numpy as np
import asyncio

from database import engine, Base, get_db, AsyncSessionLocal
import models
import schemas
from services.data_ingestion import ingest_all_data
from services.ml_predictor import predict_trendline

from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend
from fastapi_cache.decorator import cache

async def periodic_ingestion():
    while True:
        await asyncio.sleep(900)  # 15 minutes delay (900 seconds)
        try:
            async with AsyncSessionLocal() as session:
                print("Running periodic data ingestion...")
                await ingest_all_data(session)
                print("Periodic data ingestion complete.")
        except Exception as e:
            print(f"Error in periodic ingestion: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize cache
    FastAPICache.init(InMemoryBackend())
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    # Run initial data ingestion
    async with AsyncSessionLocal() as session:
        print("Starting data ingestion...")
        await ingest_all_data(session)
        print("Data ingestion complete.")
        
    # Start background polling task
    asyncio.create_task(periodic_ingestion())
    
    yield

app = FastAPI(title="Stock Data Intelligence Dashboard APIs", lifespan=lifespan)

# Allow CORS for Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/companies", response_model=list[schemas.CompanyOut])
@cache(expire=300)
async def get_companies(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Company))
    return result.scalars().all()

@app.get("/data/{symbol}", response_model=list[schemas.StockPriceOut])
@cache(expire=300) # Cache stock data endpoints for 300 seconds
async def get_stock_data(symbol: str, db: AsyncSession = Depends(get_db)):
    # Return last 30 days of data by default
    stmt = select(models.StockPrice).where(models.StockPrice.symbol == symbol).order_by(desc(models.StockPrice.date)).limit(30)
    result = await db.execute(stmt)
    data = result.scalars().all()
    if not data:
        raise HTTPException(status_code=404, detail="Symbol not found")
    # Return chronologically ascending
    return data[::-1]

@app.get("/summary/{symbol}", response_model=schemas.StockSummary)
@cache(expire=300) # Cache for 300 seconds
async def get_summary(symbol: str, db: AsyncSession = Depends(get_db)):
    # Fetch last 30 days closing prices to compute volatility and get the latest 52-week values
    stmt = select(models.StockPrice).where(models.StockPrice.symbol == symbol).order_by(desc(models.StockPrice.date)).limit(30)
    result = await db.execute(stmt)
    data = result.scalars().all()
    
    if not data:
        raise HTTPException(status_code=404, detail="Symbol not found")
        
    latest = data[0]
    
    # Compute average close over last 30 days
    closes = [row.close for row in data]
    avg_close = sum(closes) / len(closes)
    
    # Volatility = standard deviation of daily returns over the last 30 days
    valid_returns = [row.daily_return for row in data if row.daily_return is not None]
    if len(valid_returns) > 1:
        volatility = float(np.std(valid_returns, ddof=1))
    else:
        volatility = 0.0
        
    return schemas.StockSummary(
        symbol=symbol,
        high_52=latest.high_52 or 0.0,
        low_52=latest.low_52 or 0.0,
        average_close=avg_close,
        volatility=volatility,
        last_close=latest.close
    )

@app.get("/compare", response_model=schemas.ComparisonOut)
@cache(expire=300) # Cache for 300 seconds
async def compare_stocks(symbol1: str = Query(...), symbol2: str = Query(...), db: AsyncSession = Depends(get_db)):
    stmt1 = select(models.StockPrice.date, models.StockPrice.close).where(models.StockPrice.symbol == symbol1).order_by(desc(models.StockPrice.date)).limit(90)
    stmt2 = select(models.StockPrice.date, models.StockPrice.close).where(models.StockPrice.symbol == symbol2).order_by(desc(models.StockPrice.date)).limit(90)
    
    res1 = await db.execute(stmt1)
    res2 = await db.execute(stmt2)
    
    dict1 = {row.date: row.close for row in res1.all()}
    dict2 = {row.date: row.close for row in res2.all()}
    
    # Find common dates
    common_dates = list(set(dict1.keys()).intersection(set(dict2.keys())))
    if len(common_dates) < 2:
        raise HTTPException(status_code=400, detail="Not enough overlapping data to compare")
        
    closes1 = [dict1[d] for d in common_dates]
    closes2 = [dict2[d] for d in common_dates]
    
    correlation = np.corrcoef(closes1, closes2)[0, 1]
    if math.isnan(correlation):
        correlation = 0.0
        
    return schemas.ComparisonOut(
        symbol1=symbol1,
        symbol2=symbol2,
        correlation=float(correlation)
    )

@app.get("/predict/{symbol}", response_model=schemas.PredictionOut)
async def get_prediction(symbol: str, db: AsyncSession = Depends(get_db)):
    # Basic trendline prediction (not financial advice)
    stmt = select(models.StockPrice.date, models.StockPrice.close).where(models.StockPrice.symbol == symbol).order_by(desc(models.StockPrice.date)).limit(30)
    result = await db.execute(stmt)
    data = result.all()
    
    if len(data) < 5:
        raise HTTPException(status_code=400, detail="Not enough data points")
        
    data = data[::-1] # chronologically
    dates = [row.date for row in data]
    prices = [row.close for row in data]
    
    pred_dates, pred_prices, desc_text = predict_trendline(dates, prices)
    
    return schemas.PredictionOut(
        symbol=symbol,
        predicted_dates=pred_dates,
        predicted_prices=pred_prices,
        trend_description=desc_text
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
