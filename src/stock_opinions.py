import requests
from bs4 import BeautifulSoup
from stock_data import get_stock_code

def get_stock_opinions(query):
    code = get_stock_code(query)
    
    if not code.isdigit():
        # US Stock
        try:
            import yfinance as yf
            ticker = yf.Ticker(code)
            # Fetch recent recommendations
            rec = ticker.recommendations
            if rec is not None and not rec.empty:
                recent = rec.tail(5)
                # Convert DataFrame to list of dicts. We have to handle indices.
                # Just stringify the records for simplicity.
                opinions = recent.to_dict(orient="records")
                return {
                    "stockCode": code,
                    "opinions": opinions
                }
        except Exception as e:
            return {"error": str(e)}
        return {"stockCode": code, "opinions": "No opinion data found for US stock."}

    # Korean stock - scrape Naver Finance Research
    url = f"https://finance.naver.com/research/company_list.naver?searchType=itemCode&itemCode={code}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}
    try:
        res = requests.get(url, headers=headers)
        
        # Naver finance often uses euc-kr encoding
        res.encoding = 'euc-kr'
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        
        table = soup.select_one("table.type_1")
        if not table:
            return {"stockCode": code, "opinions": []}
            
        rows = table.select("tr")
        opinions = []
        for row in rows:
            cols = row.select("td")
            if len(cols) >= 5:
                title_tag = cols[0].select_one("a")
                title = title_tag.text.strip() if title_tag else cols[0].text.strip()
                firm = cols[1].text.strip()
                target_price = cols[2].text.strip()
                date = cols[4].text.strip()
                
                if title and firm:
                    opinions.append({
                        "firm": firm,
                        "title": title,
                        "target_price": target_price,
                        "date": date
                    })
                    
        return {
            "stockCode": code,
            "opinions": opinions[:5]
        }
    except Exception as e:
        return {"error": str(e)}
