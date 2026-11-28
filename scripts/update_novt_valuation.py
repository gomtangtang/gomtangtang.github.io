"""NOVT regular-session 1-minute prices, and daily EPS estimates. Authorized use only."""
import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def number(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError('Invalid number')
    return value


def extract_price(history, currency, kind):
    if currency != 'USD':
        raise ValueError('Unexpected currency')
    closes = history['Close'].dropna()
    if closes.empty:
        raise ValueError('No price')
    price = number(closes.iloc[-1])
    if price <= 0:
        raise ValueError('Invalid price')
    stamp = closes.index[-1]
    if stamp.tzinfo is None:
        raise ValueError('Missing exchange timezone')
    if kind == 'daily_close':
        # Daily bar timestamp is session date, not exact trade time.
        # Keep it as the bar timestamp; label as daily close on the page.
        pass
    return {'price': price, 'price_at': stamp.isoformat(), 'price_kind': kind}


def extract_eps(estimates):
    result = {}
    for key in ('0y', '+1y'):
        try:
            row = estimates.loc[key]
            if isinstance(row.get('currency'), str) and row['currency'] not in ('USD', ''):
                raise ValueError('Unexpected currency')
            result[key] = {'eps': number(row['avg'])}
        except (ValueError, TypeError, KeyError):
            continue
    if not result:
        raise ValueError('No annual EPS estimates')
    return {'estimates': result, 'eps_updated_at': now()}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    temp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path('novt-valuation-local.json'))
    parser.add_argument('--eps-cache', type=Path, default=Path('.valuation-cache/novt-eps.json'))
    args = parser.parse_args()
    import yfinance as yf
    t = yf.Ticker('NOVT')
    result = {'ticker': 'NOVT', 'currency': 'USD', 'updated_at': now(), 'source': 'Yahoo Finance via yfinance'}
    for period, interval, kind in [('5d','1m','minute'),('10d','1d','daily_close')]:
        try:
            hist = t.history(period=period, interval=interval, auto_adjust=False, prepost=False, raise_errors=True, timeout=20)
            result.update(extract_price(hist, t.get_history_metadata().get('currency'), kind))
            break
        except Exception as e:
            print('Price attempt failed:', type(e).__name__)
    try:
        cached = json.loads(args.eps_cache.read_text())
        if cached['eps_updated_at'][:10] != now()[:10] or not all(k in cached['estimates'] for k in ('0y','+1y')):
            raise ValueError('Cache expired/incomplete')
        for k in ('0y','+1y'):
            number(cached['estimates'][k]['eps'])
        result.update(cached)
    except (OSError, ValueError, TypeError, KeyError):
        try:
            eps = extract_eps(t.get_earnings_estimate())
            result.update(eps)
            if len(eps['estimates']) == 2:
                write(args.eps_cache, eps)
        except Exception as e:
            print('EPS attempt failed:', type(e).__name__)
    complete = 'price' in result and len(result.get('estimates',{})) == 2
    result['status'] = 'ok' if complete else 'partial' if ('price' in result or result.get('estimates')) else 'unavailable'
    write(args.output, result)
    print('NOVT valuation status:', result['status'])

if __name__ == '__main__':
    main()
