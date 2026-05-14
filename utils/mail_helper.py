from flask_mail import Mail, Message

mail = Mail()

def send_prediction_email(to_email, user_name, ticker, result):
    subject = f"Your Stock Prediction Report — {ticker}"

    up_color = "#16a34a" if result["direction"] == "UP" else "#dc2626"
    up_bg = "#ecfdf5" if result["direction"] == "UP" else "#fef2f2"
    up_border = "#a7f3d0" if result["direction"] == "UP" else "#fecaca"
    arrow = "📈" if result["direction"] == "UP" else "📉"

    body = f"""
    <html>
    <body style="font-family: Inter, sans-serif; max-width: 600px; margin: auto; padding: 24px; background: #0f0f1a; color: #e0e0e0;">

        <div style="text-align:center; margin-bottom: 24px;">
            <h1 style="color: #6366f1;">📊 StockPredict AI</h1>
            <p style="color: #888;">Your Personal Stock Prediction Report</p>
        </div>

        <p>Hi <strong>{user_name}</strong>,</p>
        <p>Here is your stock prediction report for <strong>{ticker}</strong>:</p>

        <div style="background: {up_bg}; border: 2px solid {up_border}; border-radius: 12px; padding: 20px; text-align: center; margin: 24px 0;">
            <h2 style="color: {up_color}; margin: 0;">{arrow} Tomorrow's Prediction: {result["direction"]}</h2>
            <p style="color: {up_color}; margin: 8px 0 0;">Confidence: {result["confidence"]}%</p>
        </div>

        <table style="width:100%; border-collapse: collapse; margin-bottom: 24px; background: #1a1a2e;">
            <tr style="background: #6366f1;">
                <td style="padding: 12px; font-weight: 600; color: white;">Metric</td>
                <td style="padding: 12px; font-weight: 600; color: white;">Value</td>
            </tr>
            <tr>
                <td style="padding: 12px; color: #ccc;">Stock Ticker</td>
                <td style="padding: 12px; color: white; font-weight: 600;">{ticker}</td>
            </tr>
            <tr style="background: #16162a;">
                <td style="padding: 12px; color: #ccc;">Predicted Price</td>
                <td style="padding: 12px; color: white; font-weight: 600;">${result["predicted_price"]}</td>
            </tr>
            <tr>
                <td style="padding: 12px; color: #ccc;">Current Price</td>
                <td style="padding: 12px; color: white; font-weight: 600;">${result["current_price"]}</td>
            </tr>
            <tr style="background: #16162a;">
                <td style="padding: 12px; color: #ccc;">Best Model</td>
                <td style="padding: 12px; color: white; font-weight: 600;">{result["best_model"]}</td>
            </tr>
        </table>

        <p style="color: #666; font-size: 0.85rem; margin-top: 32px; border-top: 1px solid #333; padding-top: 16px;">
            ⚠️ This report is for educational purposes only. Not financial advice.<br><br>
            © 2026 StockPredict AI | Aatreyee Nag
        </p>
    </body>
    </html>
    """

    msg = Message(subject=subject, recipients=[to_email], html=body)
    mail.send(msg)