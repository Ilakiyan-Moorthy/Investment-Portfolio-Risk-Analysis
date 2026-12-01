"""Portfolio risk study. Default uses explicitly synthetic data; --live downloads historical prices."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize

ASSETS = ['AAPL','MSFT','JPM','XOM','JNJ','GLD']
BENCH = 'SPY'
RF = .04
DAYS = 252
ROOT = Path(__file__).resolve().parent

def prices(live=False):
    if live:
        import yfinance as yf
        p = yf.download(ASSETS+[BENCH], start='2020-01-01', end='2026-01-01', auto_adjust=True, progress=False)['Close']
        return p[ASSETS+[BENCH]].dropna()
    rng = np.random.default_rng(42)
    dates = pd.bdate_range('2020-01-01','2025-12-31')
    market = rng.normal(.00035,.011,len(dates))
    beta = np.array([1.2,1.1,1,.8,.5,.1,1])
    noise = rng.normal(0,1,(len(dates),7))*np.array([.012,.010,.011,.016,.008,.010,.001])
    r = market[:,None]*beta+noise+np.array([.0002,.00025,.0001,.00005,.00003,.00012,0])
    return pd.DataFrame(100*np.exp(np.cumsum(r,axis=0)),index=dates,columns=ASSETS+[BENCH])

def metrics(r):
    wealth=(1+r).cumprod()
    peak=wealth.cummax().clip(lower=1)
    vol=r.std()*np.sqrt(DAYS)
    return pd.Series({'CAGR':wealth.iloc[-1]**(DAYS/len(r))-1,'Annualised mean return':r.mean()*DAYS,'Annualised volatility':vol,'Sharpe ratio':(r.mean()*DAYS-RF)/vol,'Maximum drawdown':(wealth/peak-1).min()})

def optimise(train):
    mu=train.mean().values*DAYS
    cov=train.cov().values*DAYS
    def objective(w): return -(w@mu-RF)/np.sqrt(w@cov@w)
    res=minimize(objective,np.ones(len(ASSETS))/len(ASSETS),bounds=[(0,.4)]*len(ASSETS),constraints=[{'type':'eq','fun':lambda w:w.sum()-1}],method='SLSQP',options={'ftol':1e-12})
    if not res.success: raise RuntimeError(res.message)
    return res.x

def run(live=False):
    out=ROOT/'outputs'/('historical' if live else 'synthetic_demo'); out.mkdir(parents=True,exist_ok=True)
    p=prices(live); r=p.pct_change().dropna(); train=r.loc[:'2023-12-31',ASSETS]; test=r.loc['2024-01-01':]
    assert len(train)>0 and len(test)>0
    w=optimise(train); equal=np.ones(len(ASSETS))/len(ASSETS)
    assert np.isclose(w.sum(),1) and np.all(w>=-1e-8) and np.all(w<=.40000001)
    strategies=pd.DataFrame({'Equal weight':test[ASSETS]@equal,'Optimised':test[ASSETS]@w,'SPY':test[BENCH]})
    stats=strategies.apply(metrics).T; stats.to_csv(out/'portfolio_metrics.csv'); test.apply(metrics).T.to_csv(out/'asset_metrics.csv')
    pd.DataFrame({'Equal weight':equal,'Optimised':w},index=ASSETS).to_csv(out/'weights.csv')
    corr=test[ASSETS].corr(); corr.to_csv(out/'correlations.csv'); p.to_csv(out/'prices.csv',index_label='Date')
    label='Historical adjusted prices' if live else 'SYNTHETIC DEMO — not market results'
    wealth=(1+strategies).cumprod()
    for frame,name,title,ylabel in [(wealth,'growth','Growth of $1','Portfolio value ($)'),(wealth/wealth.cummax().clip(lower=1)-1,'drawdown','Drawdown','Drawdown (decimal)')]:
        ax=frame.plot(figsize=(10,5),title=title+' | '+label); ax.set_ylabel(ylabel); ax.grid(alpha=.25); ax.figure.tight_layout(); ax.figure.savefig(out/(name+'.png'),dpi=150); plt.close(ax.figure)
    fig,ax=plt.subplots(figsize=(7,6)); im=ax.imshow(corr,vmin=-1,vmax=1,cmap='coolwarm'); ax.set_xticks(range(6),ASSETS); ax.set_yticks(range(6),ASSETS)
    for i in range(6):
        for j in range(6): ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center')
    fig.colorbar(im); ax.set_title('Asset correlations | '+label,fontsize=10); fig.tight_layout(); fig.savefig(out/'correlations.png',dpi=150); plt.close(fig)
    print(label); print(stats.round(4)); print('Optimised weights:',dict(zip(ASSETS,w.round(4))))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--live',action='store_true'); run(parser.parse_args().live)
