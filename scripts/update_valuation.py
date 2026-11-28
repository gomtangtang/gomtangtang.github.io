"""Fetch annual EPS estimates and last daily closing price for ADI.
Use only in accordance with the data provider's terms and permissions.
"""
import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def number(value):
    n = float(value)
    if not math.isfinite(n):
        raise ValueError('Missing or non-finite financial value')
    return n


def extract(estimates, history, currency):
    if currency != 'USD':
        raise ValueError('Unexpected price currency')
    closes = history['Close'].dropna()
    if closes.empty:
        raise ValueError('Missing daily price')
    price = number(closes.iloc[-1])
    if price <= 0:
        raise ValueError('Invalid price')
    result = {}
    for key in ('0y', '+1y'):
        row = estimates.loc[key]
        eps = number(row['avg'])
        if 'currency' in row and isinstance(row['currency'], str) and row['currency'] not in ('USD', ''):
            raise ValueError('Unexpected EPS currency')
        methodology = row.get('methodology')
        result[key] = {'eps': eps, 'methodology': methodology if isinstance(methodology, str) else None}
    return {'status': 'ok', 'ticker': 'ADI', 'currency': currency, 'price': price,
            'price_date': closes.index[-1].date().isoformat(), 'estimates': result,
            'updated_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'source': 'Yahoo Finance via yfinance'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path('valuation-local.json'))
    args = parser.parse_args()
    import yfinance as yf
    ticker = yf.Ticker('ADI')
    estimates = ticker.get_earnings_estimate()
    history = ticker.history(period='10d', interval='1d', auto_adjust=False, raise_errors=True)
    result = extract(estimates, history, ticker.get_history_metadata().get('currency'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix('.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    temp.replace(args.output)
    print('Updated ADI valuation, price date:', result['price_date'])


if __name__ == '__main__':
    main()
