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

## Setup and Installation

### Prerequisites
- Python 3.10+
- Node.js (v20+ or v22+)

### Backend Setup

1. Open a terminal and navigate to the project root directory.
2. Create and activate a Python virtual environment:
   For Windows:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
   For macOS/Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the required Python packages:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Start the FastAPI server (it runs on port 8000 by default):
   ```bash
   python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
   ```

Note: On the first startup, the backend may take a few seconds to ingest the historical SQLite database payload via the yfinance API.

### Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the necessary Node modules:
   ```bash
   npm install --legacy-peer-deps
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open your web browser and navigate to `http://localhost:5173/` to view the dashboard.

## API Documentation

Once the backend is running, FastAPI automatically generates comprehensive Swagger documentation. You can view all available REST endpoints, request parameters, and response schemas by visiting:
`http://127.0.0.1:8000/docs`

Available Endpoints:
- `GET /companies`: Returns the seeded company list.
- `GET /data/{symbol}`: Returns the trailing historical records and calculated metrics.
- `GET /summary/{symbol}`: Returns aggregate numbers for High/Low/Average/Volatility.
- `GET /compare`: Compares two given stock symbols to find their correlation.
- `GET /predict/{symbol}`: Computes and returns the linear regression prediction points.
