import requests
from bs4 import BeautifulSoup
from stock_data import get_stock_code
import yfinance as yf

# For keyword expansion demonstration
KEYWORD_MAP = {
    "삼성SDI": ["2차전지", "전기차", "리튬이온배터리", "배터리"],
    "에코프로": ["2차전지", "양극재", "전기차"],
    "삼성전자": ["반도체", "스마트폰", "파운드리", "AI"],
    "현대차": ["전기차", "자동차", "수소차", "현대차그룹"],
    "SK하이닉스": ["반도체", "HBM", "DDR5", "AI"],
}

def get_stock_news(query):
    # Resolve code and name
    code = get_stock_code(query)
    name = query
    
    if code.isdigit():
        try:
            from pykrx import stock
            name = stock.get_market_ticker_name(code)
        except:
            pass
    elif not code.isdigit():
        # US stock
        try:
            ticker = yf.Ticker(code)
            name = ticker.info.get("longName", query)
        except:
            pass

    keywords = KEYWORD_MAP.get(name, ["주가", "실적", "전망"])
    search_query = f"{name} " + " ".join(keywords)
    
    url = f"https://search.naver.com/search.naver?where=news&query={search_query}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}
    
    try:
        res = requests.get(url, headers=headers)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        
        news_list = soup.select(".news_area")
        results = []
        for article in news_list[:5]:
            title_tag = article.select_one(".news_tit")
            title = title_tag.get("title") or title_tag.text
            link = title_tag.get("href")
            
            desc_tag = article.select_one(".api_txt_lines.dsc_txt_wrap")
            desc = desc_tag.text if desc_tag else ""
            
            results.append({
                "title": title,
                "link": link,
                "description": desc
            })
            
        return {
            "query_used": search_query,
            "expanded_keywords": keywords,
            "news": results
        }
    except Exception as e:
        return {"error": str(e)}
