# Stock Data Intelligence Dashboard

## Objective

The objective of this project is to build a full-stack financial data platform that demonstrates capabilities in data engineering, backend API development, and data visualization. The application fetches, cleans, and stores real-world stock market data, serving it through a high-performance RESTful API and visualizing it in a dynamic, highly responsive web dashboard. It features advanced analytical calculations, including moving averages, trailing 52-week data points, standard deviation for volatility, Pearson correlation between two stocks, and a machine learning model for trendline prediction.

## Tech Stack

### Backend
- Language: Python 3
- Framework: FastAPI
- Database: SQLite (configured with async driver `aiosqlite` and SQLAlchemy ORM)
- Data Ingestion & Processing: Pandas, NumPy, yfinance
- Machine Learning: Scikit-learn (for linear regression predictions)
- Caching: fastapi-cache2 (in-memory backend)

### Frontend
- Framework: React (bootstrapped with Vite)
- Styling: Vanilla CSS (implementing a custom dark-theme glassmorphism design system)
- Data Visualization: Chart.js (via react-chartjs-2)
- Icons: Lucide React

## Key Features

1. Automated Data Pipeline: An asynchronous background task fetches and cleans the last 365 days of stock data from Yahoo Finance on startup and periodically refreshes it automatically.
2. Advanced Metrics: Calculates Daily Returns, 7-Day Moving Averages, and exact rolling 365-day 52-Week Highs and Lows.
3. Custom Analytics: 
   - Volatility Score: Computes the standard deviation of daily returns over the trailing 30 days.
   - Correlation Matrix: Live calculation of the Pearson correlation coefficient between any two selected stocks over a 90-day period.
   - Trendline Prediction: A simple Scikit-learn Linear Regression model projecting a short-term trajectory.
4. Auto-Refreshing Interface: The frontend silently polls the backend REST APIs at regular intervals, updating charting components automatically.
5. High Performance: The FastAPI implementation heavily utilizes async/await patterns and an in-memory TTL caching mechanism to guarantee low-latency API responses.
