# 📊 StockPredict AI

An AI-powered stock market prediction web application built with Flask REST API, Machine Learning, and JWT Authentication.



## 🧠 Features
- 🔮 Real-time stock price predictions using 3 ML models
- 📈 Interactive candlestick charts with Moving Averages
- 🤖 Automated best model selection based on R² score
- 🔐 JWT-based user authentication
- 📧 Email prediction reports via Gmail SMTP
- 📊 Model performance comparison dashboard
- 🌙 Dark themed responsive UI

## 🛠️ Tech Stack

| Category | Technology |
| Backend | Python, Flask, REST API |
| Machine Learning | scikit-learn, XGBoost |
| Authentication | Flask-JWT-Extended, bcrypt |
| Database | SQLite |
| Charts | Plotly.js |
| Data Source | yfinance (Yahoo Finance) |
| Email | Flask-Mail, Gmail SMTP |
| Frontend | HTML, CSS, JavaScript |

## 🤖 ML Models Used
- **Linear Regression** — Baseline model
- **Random Forest** — Ensemble learning
- **XGBoost** — Gradient boosting (usually best performer)

## 📊 Features Used for Prediction
- Open, High, Low, Close, Volume
- MA10 (10-day Moving Average)
- MA50 (50-day Moving Average)
- RSI (Relative Strength Index)
- Daily Return %

## 📁 Project Structure
