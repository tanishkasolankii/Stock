from sqlalchemy import Column, Integer, String, Float, Date, Index
from database import Base

class Company(Base):
    __tablename__ = "companies"

    symbol = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=True)
    sector = Column(String, nullable=True)

class StockPrice(Base):
    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    date = Column(Date, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)
    daily_return = Column(Float, nullable=True)
    ma_7 = Column(Float, nullable=True)
    
    # 52-week High/Low (computed over trailing 365 days)
    high_52 = Column(Float, nullable=True)
    low_52 = Column(Float, nullable=True)
    
    __table_args__ = (
        Index('idx_symbol_date', 'symbol', 'date'),
    )
