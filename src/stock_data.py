from pykrx import stock
import yfinance as yf
from datetime import datetime, timedelta

def get_stock_code(query):
    if query.isdigit():
        return query
        
    today = datetime.today()
    for _ in range(7):
        today_str = today.strftime("%Y%m%d")
        try:
            tickers = stock.get_market_ticker_list(today_str, market="ALL")
            if tickers:
                for t in tickers:
                    name = stock.get_market_ticker_name(t)
                    if name == query or query in name:
                        return t
                break
        except Exception:
            pass
        today -= timedelta(days=1)
            
    return query

def get_stock_data(query, n_days=5):
    code = get_stock_code(query)
    today = datetime.now()
    start_date = today - timedelta(days=n_days + 15)
    
    today_str = today.strftime("%Y%m%d")
    start_str = start_date.strftime("%Y%m%d")
    
    if code.isdigit():
        # Korean Stock
        df_ohlcv = stock.get_market_ohlcv(start_str, today_str, code)
        if df_ohlcv.empty:
            return {"error": "Stock not found or no data"}
            
        df_ohlcv = df_ohlcv.tail(n_days)
        prices = [{"date": str(d.date()), "close": int(r["종가"]), "volume": int(r["거래량"])} for d, r in df_ohlcv.iterrows()]
        
        df_fundamental = stock.get_market_fundamental(today_str, today_str, code)
        per = float(df_fundamental["PER"].iloc[0]) if not df_fundamental.empty and "PER" in df_fundamental.columns else None
        
        df_investor = stock.get_market_trading_volume_by_investor(start_str, today_str, code)
        investor_data = {}
        if not df_investor.empty:
            last_day_investor = df_investor.iloc[-1]
            investor_data = {
                "retail": int(last_day_investor.get("개인", 0)),
                "institution": int(last_day_investor.get("기관합계", 0)),
                "foreign": int(last_day_investor.get("외국인", 0))
            }
            
        return {
            "stockCode": code,
            "stockName": stock.get_market_ticker_name(code),
            "prices": prices,
            "per": per,
            "investor_volume": investor_data
        }
    else:
        # US Stock
        ticker = yf.Ticker(code)
        hist = ticker.history(period=f"{n_days}d")
        if hist.empty:
            return {"error": "Stock not found or no data"}
            
        prices = [{"date": str(d.date()), "close": float(r["Close"]), "volume": int(r["Volume"])} for d, r in hist.iterrows()]
        
        info = ticker.info
        per = info.get("trailingPE")
        
        investor_data = {
            "retail": "N/A",
            "institution": f"{info.get('heldPercentInstitutions', 0)*100:.2f}%" if info.get("heldPercentInstitutions") else "N/A",
            "foreign": "N/A"
        }
        
        return {
            "stockCode": code,
            "stockName": info.get("longName", code),
            "prices": prices,
            "per": per,
            "investor_volume": investor_data
        }
