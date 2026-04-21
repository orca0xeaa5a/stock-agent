import pytest
from stock_data import get_stock_data, get_stock_code
from unittest.mock import patch, MagicMock

def test_get_stock_code():
    assert get_stock_code("005930") == "005930"

@patch('stock_data.stock')
def test_get_stock_data_kr(mock_stock):
    mock_stock.get_market_ticker_name.return_value = "삼성전자"
    
    mock_df_ohlcv = MagicMock()
    mock_df_ohlcv.empty = False
    mock_df_ohlcv.iterrows.return_value = []
    mock_stock.get_market_ohlcv.return_value = mock_df_ohlcv
    
    mock_df_fundamental = MagicMock()
    mock_df_fundamental.empty = False
    mock_df_fundamental["PER"].iloc = [15.5]
    mock_df_fundamental.columns = ["PER"]
    mock_stock.get_market_fundamental.return_value = mock_df_fundamental
    
    mock_df_investor = MagicMock()
    mock_df_investor.empty = False
    # Mocking iloc[-1] dict-like access
    mock_df_investor.iloc = [{"개인": 500, "기관합계": 300, "외국인": 200}]
    mock_stock.get_market_trading_volume_by_investor.return_value = mock_df_investor

    res = get_stock_data("005930")
    assert res["stockCode"] == "005930"
    assert res["stockName"] == "삼성전자"
    assert res["per"] == 15.5
    assert res["investor_volume"]["retail"] == 500
