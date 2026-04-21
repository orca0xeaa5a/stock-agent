import pytest
from stock_news import get_stock_news
from unittest.mock import patch, MagicMock
import sys

# Mock pykrx specifically to avoid import errors inside function if it occurs
mock_pykrx = MagicMock()
mock_pykrx.stock.get_market_ticker_name.return_value = "삼성SDI"
sys.modules['pykrx'] = mock_pykrx

@patch('stock_news.yf')
@patch('stock_news.requests.get')
@patch('stock_news.get_stock_code', return_value="005930")
def test_get_stock_news(mock_get_code, mock_requests_get, mock_yf):
    class MockRes:
        text = '''
        <div class="news_area">
            <a class="news_tit" href="http://link" title="News Title">Title</a>
            <div class="api_txt_lines dsc_txt_wrap">Desc</div>
        </div>
        '''
        def raise_for_status(self): pass
    
    mock_requests_get.return_value = MockRes()
    
    # We pass '삼성SDI' as query to ensure keywords match
    res = get_stock_news("삼성SDI")
    
    assert "error" not in res
    assert "삼성SDI" in res["query_used"]
    assert "2차전지" in res["expanded_keywords"]
    assert len(res["news"]) == 1
    assert res["news"][0]["title"] == "News Title"
