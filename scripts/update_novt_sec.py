import json, os, re, sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CIK = '0001076930'
URL = f'https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json'
TAGS = {'revenue': (['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet'],'USD'), 'operating_income': (['OperatingIncomeLoss'],'USD'), 'net_income': (['NetIncomeLoss','ProfitLoss'],'USD'), 'diluted_eps': (['EarningsPerShareDiluted'],'USD/shares'), 'operating_cash_flow': (['NetCashProvidedByUsedInOperatingActivities'],'USD'), 'capex': (['PaymentsToAcquirePropertyPlantAndEquipment'],'USD')}

def extract(data):
    facts = data['facts']['us-gaap']; candidates = {}
    for key,(tags,unit) in TAGS.items():
        rows=[]
        for priority,tag in enumerate(tags):
            for r in facts.get(tag,{}).get('units',{}).get(unit,[]):
                if r.get('form') not in ('10-K','10-K/A') or not r.get('start') or not r.get('end') or not r.get('filed') or not isinstance(r.get('val'),(int,float)): continue
                duration=(date.fromisoformat(r['end'])-date.fromisoformat(r['start'])).days
                if 350 <= duration <= 380:
                    rows.append((r['end'],r['filed'],-priority,r.get('accn',''),r,tag))
        candidates[key]=rows
    if not candidates['revenue']: raise ValueError('No annual revenue found')
    end=max(r[0] for r in candidates['revenue']); result={}
    for key,rows in candidates.items():
        matching=[r for r in rows if r[0]==end]
        if matching:
            _,_,_,_,r,tag=max(matching,key=lambda x:x[:4]); result[key]={'value':r['val'],'filed':r['filed'],'tag':tag,'accession':r.get('accn'),'start':r['start']}
    if all(k in result for k in ('operating_cash_flow','capex')) and result['operating_cash_flow']['start']==result['capex']['start']:
        result['free_cash_flow']={'value':result['operating_cash_flow']['value']-result['capex']['value'],'calculated':True}
    return {'ticker':'NOVT','cik':CIK,'period_end':end,'basis':'GAAP annual (10-K/10-K/A)','metrics':result,'source':URL,'updated_at':datetime.now(timezone.utc).isoformat(timespec='seconds')}

def main():
    contact=os.environ.get('SEC_CONTACT','').strip()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',contact):
        print('SEC_CONTACT not configured; financial data update skipped.',file=sys.stderr); return
    req=Request(URL,headers={'User-Agent':f'Gomtangtang Research {contact}','Accept':'application/json'})
    with urlopen(req,timeout=45) as response: data=json.load(response)
    result=extract(data); output=ROOT/'data'/'novt-sec.json'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Updated NOVT annual facts:',result['period_end'])
if __name__=='__main__': main()
