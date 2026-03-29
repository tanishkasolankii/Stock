from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import Optional

class CompanyOut(BaseModel):
    symbol: str
    name: Optional[str] = None
    sector: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

class StockPriceOut(BaseModel):
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int
    daily_return: Optional[float] = None
    ma_7: Optional[float] = None
    
    model_config = ConfigDict(from_attributes=True)

class StockSummary(BaseModel):
    symbol: str
    high_52: float
    low_52: float
    average_close: float
    volatility: float
    last_close: float

class PredictionOut(BaseModel):
    symbol: str
    predicted_dates: list[date]
    predicted_prices: list[float]
    trend_description: str

class ComparisonOut(BaseModel):
    symbol1: str
    symbol2: str
    correlation: float
