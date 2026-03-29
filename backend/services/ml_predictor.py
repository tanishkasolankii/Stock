import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import timedelta

def predict_trendline(dates, prices, days_to_predict=7):
    """
    Basic trendline prediction (not financial advice).
    Uses standard Linear Regression on the past data array.
    dates: list of datetime.date
    prices: list of floats representing close prices
    returns: (predicted_dates, predicted_prices, description)
    """
    if len(prices) < 2:
        return [], [], "Not enough data points for prediction."
        
    # Convert dates to numerical format (days since start)
    start_date = dates[0]
    X = np.array([(d - start_date).days for d in dates]).reshape(-1, 1)
    y = np.array(prices)
    
    model = LinearRegression()
    model.fit(X, y)
    
    last_date = dates[-1]
    last_day_val = (last_date - start_date).days
    
    future_X = np.array([last_day_val + i for i in range(1, days_to_predict + 1)]).reshape(-1, 1)
    future_y = model.predict(future_X)
    
    predicted_dates = [last_date + timedelta(days=i) for i in range(1, days_to_predict + 1)]
    
    # Description based on slope
    slope = model.coef_[0]
    if slope > 0.5:
        trend = "Strong Uptrend"
    elif slope > 0:
        trend = "Slight Uptrend"
    elif slope < -0.5:
        trend = "Strong Downtrend"
    else:
        trend = "Slight Downtrend"
        
    return predicted_dates, future_y.tolist(), f"Basic linear projection: {trend}"
