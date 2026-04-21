# Implementation Plan: Stock Info ActionGroup Tools

This plan details the implementation of three AWS Bedrock ActionGroup tools using Python and AWS SAM.

## User Review Required
> [!IMPORTANT]
> The tools "Stock News Fetcher" and "Investment Firm Opinions Fetcher" require external sources. I plan to use common search avenues like Naver Finance/News for news/opinions or dummy mock implementation if no API is available. Will this be acceptable? Standard free public portals will be scraped or accessed via `requests`/`beautifulsoup4`. 
> Also, for real-time stock data in Korea, `pykrx` is a very reliable open-source library that we can use for prices, PER, and trader volume. For US stocks, `yfinance` can be used.

## Proposed Changes

### Setup and Configuration
#### [NEW] `template.yaml`
AWS SAM template defining a single Lambda Function that acts as the Bedrock ActionGroup handler.

#### [NEW] `openapi.yaml`
OpenAPI 3.0 specification defining the 3 tools so Bedrock Agent knows how to call them.

#### [NEW] `requirements.txt`
Dependencies: `pykrx`, `yfinance`, `requests`, `beautifulsoup4`, `boto3`.

### Tool Implementations
We will structure the code under a `src/` directory.

#### [NEW] `src/app.py`
The main Lambda handler that parses the Bedrock ActionGroup `actionGroup`, `apiPath`, etc., and dispatches the request to the appropriate tool function.

#### [NEW] `src/stock_data.py` (Tool 1)
Fetches:
- n-day volume
- PER
- trader type volume (foreign, inst, retail)
- n-day stock price
Uses `pykrx` for KRX and `yfinance` for US.

#### [NEW] `src/stock_news.py` (Tool 2)
Expands stock code to keywords (e.g. "삼성SDI, 2차전지, 전기차").
Searches news based on keywords (using Naver News search).

#### [NEW] `src/stock_opinions.py` (Tool 3)
Fetches analyst opinions from firms like KB증권, 미래에셋증권, JP Morgan, Goldman Sachs. (Uses Naver Finance research reports or Yahoo Finance recommendations).

### Tests
#### [NEW] `tests/test_stock_data.py`
Unit tests for Tool 1.

#### [NEW] `tests/test_stock_news.py`
Unit tests for Tool 2.

#### [NEW] `tests/test_stock_opinions.py`
Unit tests for Tool 3.

## Verification Plan
1. **Automated Tests**: Execute `pytest tests/` for all tool logic.
2. **Local Integration**: Execute `sam build` & `sam local invoke` with simulated Bedrock Agent payloads to verify Lambda behavior locally inside Docker.
