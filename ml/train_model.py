# ===============================
# Stock Market Model Training
# ===============================

import numpy as np
import pandas as pd
import yfinance as yf
import pickle
import warnings
warnings.filterwarnings("ignore")

from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ===============================
# 1. Fetch Stock Data
# ===============================
TICKER = "AAPL"
print(f"Fetching data for {TICKER}...")

df = yf.download(TICKER, start="2018-01-01", end="2024-12-31")
df.columns = df.columns.droplevel(1) if isinstance(df.columns, pd.MultiIndex) else df.columns
df = df[["Open", "High", "Low", "Close", "Volume"]]
df.dropna(inplace=True)
print(f"Data shape: {df.shape}")

# ===============================
# 2. Feature Engineering
# ===============================
def compute_rsi(series, period=14):
    delta    = series.diff()
    gain     = delta.clip(lower=0)
    loss     = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs       = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

df["MA10"]   = df["Close"].rolling(10).mean()
df["MA50"]   = df["Close"].rolling(50).mean()
df["RSI"]    = compute_rsi(df["Close"])
df["Return"] = df["Close"].pct_change()
df["Target"] = df["Close"].shift(-1)
df.dropna(inplace=True)

print(f"Data shape after features: {df.shape}")

# ===============================
# 3. Scale Data
# ===============================
feature_cols = ["Open", "High", "Low", "Close", "Volume", "MA10", "MA50", "RSI", "Return"]
scaler = MinMaxScaler()
scaled = scaler.fit_transform(df[feature_cols])

X = scaled
y = df["Target"].values

# ===============================
# 4. Train-Test Split
# ===============================
split   = int(len(X) * 0.8)
X_train = X[:split]
X_test  = X[split:]
y_train = y[:split]
y_test  = y[split:]

print(f"\nTrain: {len(X_train)} | Test: {len(X_test)}")

# ===============================
# 5. Linear Regression
# ===============================
print("\nTraining Linear Regression...")
lr = LinearRegression()
lr.fit(X_train, y_train)
lr_preds = lr.predict(X_test)
lr_mae   = mean_absolute_error(y_test, lr_preds)
lr_rmse  = np.sqrt(mean_squared_error(y_test, lr_preds))
lr_r2    = r2_score(y_test, lr_preds)
print(f"LR  — MAE: {lr_mae:.2f}, RMSE: {lr_rmse:.2f}, R2: {lr_r2:.4f}")

# ===============================
# 6. Random Forest
# ===============================
print("\nTraining Random Forest...")
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
rf_preds = rf.predict(X_test)
rf_mae   = mean_absolute_error(y_test, rf_preds)
rf_rmse  = np.sqrt(mean_squared_error(y_test, rf_preds))
rf_r2    = r2_score(y_test, rf_preds)
print(f"RF  — MAE: {rf_mae:.2f}, RMSE: {rf_rmse:.2f}, R2: {rf_r2:.4f}")

# ===============================
# 7. XGBoost
# ===============================
print("\nTraining XGBoost...")
xgb = XGBRegressor(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    verbosity=0
)
xgb.fit(X_train, y_train)
xgb_preds = xgb.predict(X_test)
xgb_mae   = mean_absolute_error(y_test, xgb_preds)
xgb_rmse  = np.sqrt(mean_squared_error(y_test, xgb_preds))
xgb_r2    = r2_score(y_test, xgb_preds)
print(f"XGB — MAE: {xgb_mae:.2f}, RMSE: {xgb_rmse:.2f}, R2: {xgb_r2:.4f}")

# ===============================
# 8. Select Best Model
# ===============================
results = {
    "Linear Regression": {"mae": round(lr_mae,  2), "rmse": round(lr_rmse,  2), "r2": round(lr_r2,  4)},
    "Random Forest":     {"mae": round(rf_mae,  2), "rmse": round(rf_rmse,  2), "r2": round(rf_r2,  4)},
    "XGBoost":           {"mae": round(xgb_mae, 2), "rmse": round(xgb_rmse, 2), "r2": round(xgb_r2, 4)},
}

best_model_name = max(results, key=lambda x: results[x]["r2"])
print(f"\n✅ Best Model: {best_model_name}")

# ===============================
# 9. Save Everything
# ===============================
pickle.dump(lr, open("model_lr.pkl", "wb"))
pickle.dump(rf, open("model_rf.pkl", "wb"))
pickle.dump(xgb, open("model_xgb.pkl", "wb"))
pickle.dump(scaler, open("scaler.pkl", "wb"))
pickle.dump(results, open("results.pkl", "wb"))
pickle.dump(best_model_name, open("best_model_name.pkl", "wb"))
print("\n✅ All models, scaler and results saved successfully!")
