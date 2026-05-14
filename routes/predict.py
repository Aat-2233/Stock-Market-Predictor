from flask import Blueprint, request, jsonify
from utils.jwt_helper import jwt_required_json
import numpy as np
import pandas as pd
import yfinance as yf
import pickle
import warnings
warnings.filterwarnings("ignore")

from sklearn.preprocessing import MinMaxScaler

# Load models
model_lr        = pickle.load(open("ml/model_lr.pkl",        "rb"))
model_rf        = pickle.load(open("ml/model_rf.pkl",        "rb"))
model_xgb       = pickle.load(open("ml/model_xgb.pkl",       "rb"))
scaler          = pickle.load(open("ml/scaler.pkl",          "rb"))
best_model_name = pickle.load(open("ml/best_model_name.pkl", "rb"))

predict_bp = Blueprint("predict", __name__)

def compute_rsi(series, period=14):
    delta    = series.diff()
    gain     = delta.clip(lower=0)
    loss     = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs       = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def get_stock_features(ticker):
    df = yf.download(ticker, period="6mo", interval="1d")
    df.columns = df.columns.droplevel(1) if isinstance(df.columns, pd.MultiIndex) else df.columns
    df = df[["Open", "High", "Low", "Close", "Volume"]]
    df["MA10"]   = df["Close"].rolling(10).mean()
    df["MA50"]   = df["Close"].rolling(50).mean()
    df["RSI"]    = compute_rsi(df["Close"])
    df["Return"] = df["Close"].pct_change()
    df.dropna(inplace=True)
    return df

@predict_bp.route("/predict", methods=["POST"])
@jwt_required_json
def predict():
    try:
        data   = request.get_json()
        ticker = data.get("ticker", "AAPL").upper().strip()

        df = get_stock_features(ticker)
        if df.empty or len(df) < 10:
            return jsonify({"error": f"Not enough data for ticker: {ticker}"}), 400

        feature_cols = ["Open", "High", "Low", "Close", "Volume", "MA10", "MA50", "RSI", "Return"]
        latest = df[feature_cols].values
        scaled = scaler.transform(latest)

        # Predictions from all 3 models
        lr_pred  = float(model_lr.predict(scaled[-1].reshape(1, -1))[0])
        rf_pred  = float(model_rf.predict(scaled[-1].reshape(1, -1))[0])
        xgb_pred = float(model_xgb.predict(scaled[-1].reshape(1, -1))[0])

        current_price = float(df["Close"].iloc[-1])

        pred_map = {
            "Linear Regression": round(lr_pred,  2),
            "Random Forest":     round(rf_pred,  2),
            "XGBoost":           round(xgb_pred, 2),
        }

        best_pred  = pred_map[best_model_name]
        direction  = "UP" if best_pred > current_price else "DOWN"
        change_pct = round(abs((best_pred - current_price) / current_price) * 100, 2)
        confidence = min(round(50 + change_pct * 5, 1), 99.0)

        # Chart data (last 90 days)
        chart_df   = df.tail(90).copy()
        chart_data = {
            "dates":  chart_df.index.strftime("%Y-%m-%d").tolist(),
            "open":   [round(float(v), 2) for v in chart_df["Open"]],
            "high":   [round(float(v), 2) for v in chart_df["High"]],
            "low":    [round(float(v), 2) for v in chart_df["Low"]],
            "close":  [round(float(v), 2) for v in chart_df["Close"]],
            "volume": [int(v) for v in chart_df["Volume"]],
            "ma10":   [round(float(v), 2) for v in chart_df["MA10"]],
            "ma50":   [round(float(v), 2) for v in chart_df["MA50"]],
        }

        return jsonify({
            "ticker":          ticker,
            "current_price":   round(current_price, 2),
            "predicted_price": best_pred,
            "direction":       direction,
            "change_pct":      change_pct,
            "confidence":      confidence,
            "best_model":      best_model_name,
            "all_predictions": pred_map,
            "chart_data":      chart_data
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    