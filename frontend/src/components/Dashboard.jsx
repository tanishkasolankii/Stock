import React, { useState, useEffect } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { TrendingUp } from 'lucide-react';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const API_BASE = 'http://127.0.0.1:8000';

export default function Dashboard() {
  const [companies, setCompanies] = useState([]);
  const [selectedSymbol, setSelectedSymbol] = useState(null);
  
  const [stockData, setStockData] = useState([]);
  const [summary, setSummary] = useState(null);
  const [prediction, setPrediction] = useState(null);
  
  const [compareSymbol, setCompareSymbol] = useState('');
  const [correlation, setCorrelation] = useState(null);
  const [loading, setLoading] = useState(true);

  // Fetch Companies on Mount
  useEffect(() => {
    fetch(`${API_BASE}/companies`)
      .then(res => res.json())
      .then(data => {
        setCompanies(data);
        if (data.length > 0) {
          setSelectedSymbol(data[0].symbol);
        }
      })
      .catch(err => console.error("Error fetching companies:", err));
  }, []);

  // Fetch Stock Data, Summary, and Prediction when symbol changes
  useEffect(() => {
    if (!selectedSymbol) return;
    setLoading(true);

    Promise.all([
      fetch(`${API_BASE}/data/${selectedSymbol}`).then(r => r.json()),
      fetch(`${API_BASE}/summary/${selectedSymbol}`).then(r => r.json()),
      fetch(`${API_BASE}/predict/${selectedSymbol}`).then(r => r.json()).catch(() => null)
    ]).then(([dataRes, summaryRes, predRes]) => {
      setStockData(dataRes);
      setSummary(summaryRes);
      setPrediction(predRes);
      setLoading(false);
      
      // Reset correlation if changing main stock
      setCompareSymbol('');
      setCorrelation(null);
    }).catch(err => {
      console.error("Error fetching components:", err);
      // Wait, ensure we reset loading state
      setLoading(false);
    });

    // Auto-refresh polling every 5 minutes (300000 ms) silently without triggering the loading overlay
    const interval = window.setInterval(() => {
      Promise.all([
        fetch(`${API_BASE}/data/${selectedSymbol}`).then(r => r.json()),
        fetch(`${API_BASE}/summary/${selectedSymbol}`).then(r => r.json()),
        fetch(`${API_BASE}/predict/${selectedSymbol}`).then(r => r.json()).catch(() => null)
      ]).then(([dataRes, summaryRes, predRes]) => {
        setStockData(dataRes);
        setSummary(summaryRes);
        setPrediction(predRes);
      }).catch(err => console.error("Auto-refresh fetch error:", err));
    }, 300000);

    return () => window.clearInterval(interval);
  }, [selectedSymbol]);

  // Handle Comparison
  useEffect(() => {
    if (!compareSymbol || !selectedSymbol) {
      setCorrelation(null);
      return;
    }
    
    fetch(`${API_BASE}/compare?symbol1=${selectedSymbol}&symbol2=${compareSymbol}`)
      .then(r => r.json())
      .then(data => setCorrelation(data.correlation))
      .catch(err => console.error("Error fetching correlation:", err));
      
  }, [compareSymbol, selectedSymbol]);

  // Prepare Chart Data
  const chartData = {
    labels: stockData.map(d => d.date),
    datasets: [
      {
        label: 'Closing Price',
        data: stockData.map(d => d.close),
        borderColor: '#eab308',
        backgroundColor: 'rgba(234, 179, 8, 0.15)',
        fill: true,
        tension: 0.4,
        pointRadius: 0,
        pointHitRadius: 10,
      },
      {
        label: '7-Day MA',
        data: stockData.map(d => d.ma_7),
        borderColor: '#fb923c',
        borderDash: [5, 5],
        tension: 0.4,
        pointRadius: 0,
        fill: false,
      }
    ]
  };

  // If prediction exists, we append those dates/prices (conceptually separating them or adding a new dataset)
  if (prediction && prediction.predicted_dates && prediction.predicted_dates.length > 0) {
    const lastRealClose = stockData.length > 0 ? stockData[stockData.length - 1].close : null;
    
    // We want to draw a line from the last real point to the predicted points
    const fullLabels = [...stockData.map(d => d.date), ...prediction.predicted_dates];
    
    // Pad the main data so it aligns with labels
    chartData.labels = fullLabels;
    
    // Pad the prediction line with nulls until the last real point
    const paddedPrediction = Array(stockData.length - 1).fill(null);
    paddedPrediction.push(lastRealClose);
    paddedPrediction.push(...prediction.predicted_prices);
    
    chartData.datasets.push({
      label: 'Trendline Prediction',
      data: paddedPrediction,
      borderColor: '#facc15',
      borderDash: [2, 4],
      tension: 0,
      fill: false,
      pointRadius: 0,
    });
  }

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: { color: '#e2e8f0' }
      },
      tooltip: {
        mode: 'index',
        intersect: false,
      }
    },
    scales: {
      x: {
        grid: { color: 'rgba(255, 255, 255, 0.05)' },
        ticks: { color: '#94a3b8' }
      },
      y: {
        grid: { color: 'rgba(255, 255, 255, 0.05)' },
        ticks: { color: '#94a3b8' }
      }
    },
    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false
    }
  };

  const selectedCompany = companies.find(c => c.symbol === selectedSymbol);

  return (
    <>
      <div className="sidebar glass-panel">
        <h2>Companies</h2>
        {companies.map(comp => (
          <div 
            key={comp.symbol}
            className={`company-item ${selectedSymbol === comp.symbol ? 'active' : ''}`}
            onClick={() => setSelectedSymbol(comp.symbol)}
          >
            <div className="company-symbol">{comp.symbol}</div>
            <div className="company-name">{comp.name || 'Unknown'}</div>
          </div>
        ))}
        {companies.length === 0 && !loading && <div style={{color: 'var(--text-secondary)'}}>No data found. Ensure backend is running.</div>}
      </div>

      <div className="main-content">
        {loading ? (
          <div className="loading-overlay">Loading data...</div>
        ) : (
          <>
            <div className="header">
              <h1>{selectedCompany?.name} <span style={{color: 'var(--text-secondary)', fontSize: '1.5rem'}}>({selectedSymbol})</span></h1>
            </div>

            {summary && (
              <div className="stats-grid">
                <div className="stat-card glass-panel">
                  <div className="stat-label">Latest Close</div>
                  <div className="stat-value">${summary.last_close?.toFixed(2)}</div>
                </div>
                <div className="stat-card glass-panel">
                  <div className="stat-label">30d Avg Close</div>
                  <div className="stat-value">${summary.average_close?.toFixed(2)}</div>
                </div>
                <div className="stat-card glass-panel">
                  <div className="stat-label">52-Week High</div>
                  <div className="stat-value" style={{color: 'var(--up-color)'}}>${summary.high_52?.toFixed(2)}</div>
                </div>
                <div className="stat-card glass-panel">
                  <div className="stat-label">52-Week Low</div>
                  <div className="stat-value" style={{color: 'var(--down-color)'}}>${summary.low_52?.toFixed(2)}</div>
                </div>
                <div className="stat-card glass-panel">
                  <div className="stat-label">30d Volatility</div>
                  <div className="stat-value">{(summary.volatility * 100).toFixed(2)}%</div>
                </div>
              </div>
            )}

            <div className="chart-container glass-panel">
              <div className="chart-header">
                <h3>Price History (Last 30 Days)</h3>
                <div className="comparison-widget">
                  <span className="stat-label">Compare vs:</span>
                  <select 
                    value={compareSymbol} 
                    onChange={e => setCompareSymbol(e.target.value)}
                  >
                    <option value="">None</option>
                    {companies.filter(c => c.symbol !== selectedSymbol).map(c => (
                      <option key={c.symbol} value={c.symbol}>{c.symbol}</option>
                    ))}
                  </select>
                  {correlation !== null && (
                    <div className="correlation-badge">
                      Correlation: {correlation.toFixed(2)}
                    </div>
                  )}
                </div>
              </div>
              <div style={{ flex: 1, minHeight: '300px' }}>
                <Line options={chartOptions} data={chartData} />
              </div>
              {prediction && !prediction.error && (
                <div className="trend-info">
                  <TrendingUp size={20} />
                  <span>{prediction.trend_description}</span>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </>
  );
}
