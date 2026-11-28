import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def widget(kind,opts,cls=''):
    return f'''<div class="market-tv {cls}"><div class="tradingview-widget-container" style="width:100%;height:100%"><div class="tradingview-widget-container__widget" style="width:100%;height:calc(100% - 24px)"></div><div class="tradingview-widget-copyright"><a href="https://www.tradingview.com/symbols/NASDAQ-ADI/" rel="noopener nofollow" target="_blank">ADI on TradingView</a> by TradingView</div><script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-{kind}.js" async>{json.dumps(opts)}</script></div></div>'''
def block(report):
    quote=widget('symbol-info',{'symbol':'NASDAQ:ADI','colorTheme':'dark','isTransparent':True,'locale':'kr','width':'100%'})
    chart=widget('advanced-chart',{'symbol':'NASDAQ:ADI','theme':'dark','interval':'D','locale':'kr','timezone':'Asia/Seoul','backgroundColor':'#141b24','gridColor':'rgba(150,160,175,0.08)','autosize':True,'allow_symbol_change':False,'hide_side_toolbar':True,'hide_top_toolbar':False,'hide_volume':False,'style':'1'},'market-chart') if report else ''
    fields=[('revenue','연간 매출'),('operating_income','영업이익'),('net_income','순이익'),('diluted_eps','희석 EPS'),('operating_cash_flow','영업현금흐름'),('free_cash_flow','잉여현금흐름*')]
    stats=''.join(f'<div class="market-stat"><span>{label}</span><strong data-sec-key="{key}">—</strong></div>' for key,label in fields)
    count='<span>보고서 누적 방문 <b data-count-path="/reports/adi.html">—</b></span>' if report else '<span>홈 누적 방문 <b data-count-path="/">—</b></span><span>ADI 보고서 방문 <b data-count-path="/reports/adi.html">—</b></span>'
    return f'''<section class="market-panel" aria-label="ADI 시장 데이터"><div class="market-kicker">MARKET DATA · NASDAQ:ADI</div><h2>ADI 시세 및 공식 재무 데이터</h2>{quote}{chart}<p>TradingView 제공 · 거래소에 따라 시세 지연 가능</p><div class="market-grid">{stats}</div><p data-sec-status aria-live="polite">SEC 공시 데이터 연결 대기 중</p><small>* 잉여현금흐름 = 영업현금흐름 − 유형자산 취득액. USD 기준. 기존 보고서의 분석 시점 수치와 다를 수 있습니다. <a href="https://www.sec.gov/edgar/browse/?CIK=6281" target="_blank" rel="noopener">SEC 공시 원문</a></small><div class="market-counts" hidden>{count}</div></section>'''
def patch(path,report):
    s=path.read_text(encoding='utf-8');s=s.replace('https://equity-atlas.github.io/','https://gomtangtang.github.io/');prefix='../' if report else ''
    if 'assets/market.js' in s:return
    s=s.replace('</head>',f'<link rel="stylesheet" href="{prefix}assets/market.css"/></head>',1)
    if report:
        s,n=re.subn(r'(<main\b[^>]*>)',lambda m:m[1]+block(True),s,count=1)
    else:
        s,n=re.subn(r'(<section\b[^>]*\bclass="library"[^>]*>)',lambda m:block(False)+m[1],s,count=1)
        if not n:s,n=re.subn(r'(<main\b[^>]*>)',lambda m:m[1]+block(False),s,count=1)
    if not n:raise ValueError(f'Insertion target missing: {path}')
    s=s.replace('</body>',f'<script src="{prefix}assets/market.js" defer></script></body>',1);path.write_text(s,encoding='utf-8')
if __name__=='__main__':
    patch(ROOT/'index.html',False);patch(ROOT/'reports'/'adi.html',True)
