import pytest
from stock_opinions import get_stock_opinions
from unittest.mock import patch

@patch('stock_opinions.requests.get')
@patch('stock_opinions.get_stock_code', return_value="005930")
def test_get_stock_opinions(mock_get_code, mock_requests_get):
    class MockRes:
        text = '''
        <table class="type_1">
            <tr>
                <td><a>BULL!</a></td>
                <td>KB증권</td>
                <td>100,000</td>
                <td></td>
                <td>2023-10-10</td>
            </tr>
        </table>
        '''
        encoding = 'utf-8'
        def raise_for_status(self): pass
        
    mock_requests_get.return_value = MockRes()
    res = get_stock_opinions("005930")
    
    assert "error" not in res
    assert res["stockCode"] == "005930"
    assert len(res["opinions"]) == 1
    assert res["opinions"][0]["firm"] == "KB증권"
    assert res["opinions"][0]["title"] == "BULL!"
