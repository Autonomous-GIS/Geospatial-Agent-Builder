import os,matplotlib.pyplot as plt,matplotlib.dates as mdates,pandas as pd
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR'];q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv'),parse_dates=['date']);q=q[(q.date>='2021-08-28')&(q.date<='2021-09-05')]
fig,ax=plt.subplots(figsize=(7.5,2.65));ax.plot(q.date,q.discharge_cfs,color='#246b8e',marker='o',lw=2,ms=4);ax.axvline(pd.Timestamp('2021-09-02'),color='#c92f3d',ls='--',lw=1)
ax.annotate('13,800 cfs · 2 Sep',xy=(pd.Timestamp('2021-09-02'),13800),xytext=(12,-25),textcoords='offset points',fontsize=8,color='#8b2530',ha='left',va='top',arrowprops={'arrowstyle':'-','color':'#8b2530'})
ax.set_ylabel('Daily discharge (cfs)\n(as supplied)',fontsize=8);ax.set_title('Provided Conestoga daily discharge | 28 Aug–5 Sep 2021',loc='left',fontsize=9.5,fontweight='bold',pad=5);ax.set_xlim(pd.Timestamp('2021-08-27 12:00'),pd.Timestamp('2021-09-05 12:00'));ax.set_ylim(0,16000)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'));ax.tick_params(axis='x',labelsize=8,pad=2);ax.tick_params(axis='y',labelsize=8);ax.grid(axis='y',alpha=.22);ax.spines[['top','right']].set_visible(False);fig.tight_layout()
fig.savefig(os.path.join(W,'ida_2021_lancaster_gauge_window.png'),dpi=180,bbox_inches='tight');plt.close(fig)
# rerun previously constructed PDF-generating script with pop-column access fixed
p=os.path.join(W,'_executed','agent_exec__904oqm6.py');src=open(p).read().replace('tract.pop*tract.geometry.intersection(fu).area/tract.area',"tract['pop']*tract.geometry.intersection(fu).area/tract.area")
exec(src)
import fitz
pdf=fitz.open(os.path.join(W,'ida_2021_lancaster_situation_report.pdf'))
for i,page in enumerate(pdf):
 page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(os.path.join(W,f'sitrep_page_{i+1}.png'))
print('refreshed PDF, pages',len(pdf))