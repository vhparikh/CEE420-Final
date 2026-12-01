"""Build the editable, provisional 48 x 36 inch course poster and preview."""
from pathlib import Path
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'poster'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
fig = plt.figure(figsize=(48,36),facecolor='#f5f4ef')
navy='#142e38'; teal='#087f82'; orange='#df732d'; muted='#435b63'
def box(x,y,w,h,color):
 fig.add_artist(Rectangle((x/48,y/36),w/48,h/36,transform=fig.transFigure,facecolor=color,edgecolor='none',zorder=-1))
def txt(x,y,s,size=27,color=navy,weight='normal',va='top'):
 return fig.text(x/48,y/36,s,fontsize=size,color=color,weight=weight,va=va,linespacing=1.35)
def para(x,y,s,width=64,size=27,color=navy):
 lines='\n'.join(textwrap.fill(p,width=width) for p in s.split('\n'))
 txt(x,y,lines,size,color)
 return y-(lines.count('\n')+1)*size/72*1.35

def heading(x,y,n,title):
 txt(x,y,n,24,teal,'bold');txt(x+.65,y,title,34,navy,'bold')
def picture(name,x,y,w,h):
 ax=fig.add_axes([x/48,y/36,w/48,h/36]);ax.imshow(Image.open(ROOT/'results/figures'/name));ax.axis('off')
box(0,30.1,48,5.9,navy)
txt(1.2,35.15,'CONNECTING PRINCETON',79,'white','bold')
txt(1.25,33.65,'Which bicycle upgrades connect the most places on a limited budget?',38,'#bfe7e2')
txt(1.25,32.55,'Diya Hundiwala & Vatsal Parikh  |  CEE 420: Urban AI  |  Princeton University',28,'white')
txt(1.25,31.65,'A network planning tool for the Municipality of Princeton',27,'white')
# Headline strip
for x,num,label in [(1.3,'66.2%','destination pairs connected today'),(16.7,'92.7%','with the modeled $500k portfolio'),(32.1,'+26.5 points','potential connectivity gain')]:
 txt(x,29.35,num,62,teal,'bold');txt(x,28.15,label,27)
txt(1.3,27.35,'Low stress = Level of Traffic Stress (LTS) 1–2; includes a 150 m last-block allowance. Modeled connectivity, not observed trips.',24,muted)
for x in [1,16.55,32.1]:box(x,3.1,14.9,23.45,'white')
x=1.55
heading(x,25.85,'01','THE PROBLEM')
para(x,24.9,'Quiet streets do not automatically form a connected bicycle network. We ask which combinations of upgrades would link the most key destinations under a fixed budget.',62)
picture('fig03_low_stress_islands.png',x,12.55,13.75,10.3)
para(x,12.45,'377 low-stress islands across the routing extent. The largest contains 51% of low-stress network length.',62,25)
heading(x,10.8,'02','DATA & METHOD')
para(x,9.85,'Data: DVRPC traffic-stress network; OpenStreetMap streets and 81 destinations; Census 2020 population; Princeton’s 2017 Bicycle Mobility Plan.',62,25)
para(x,7.95,'Street graph → low-stress islands → 573 candidate corridors → budgeted portfolio. A path-based greedy algorithm captures upgrades that pay off together; an exact integer program checks the result.',62,25)
para(x,5.6,'Validation: the heuristic is exactly optimal on 99.6% of 492 synthetic instances. On Princeton, it matches the exact solver’s primary-metric value at all 17 tested budgets; 14 are proven optimal.',62,24)
x=17.1
heading(x,25.85,'03','SAME BUDGET, MORE CONNECTIONS')
para(x,24.85,'At a $500k budget, the optimizer selects 3.63 km of upgrades, costing about $394k under illustrative medium unit costs.',62,26)
ax=fig.add_axes([22.0/48,16.9/36,8.2/48,5.8/36])
labels=['Optimizer','Single-corridor greedy','Shortest gaps first','Random (median)','2017 plan corridors'];values=[92.7,78.9,74.6,72.4,68.3]
ax.barh(range(5),[v-66.2 for v in values],color=[teal,'#7c969c','#7c969c','#7c969c',orange],height=.58)
ax.set_yticks(range(5),labels,fontsize=23);ax.invert_yaxis();ax.set_xlim(0,33);ax.set_xticks([0,10,20,30]);ax.tick_params(axis='x',labelsize=21);ax.set_xlabel('Gain above today (percentage points)',fontsize=23,labelpad=12)
for i,v in enumerate(values):ax.text(v-66.2+.5,i,f'{v:.1f}%',va='center',fontsize=23,weight='bold',color=navy)
for sp in ['top','right','left']:ax.spines[sp].set_visible(False)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
para(x,15.6,'Percent labels show total destination-pair connectivity after upgrades. Random = median of 100 trials. All strategies use the same intervention and cost assumptions.',63,23,muted)
picture('fig05_recommended_improvements.png',x,4.4,13.75,9.7)
para(x,4.25,'Purple: selected upgrades. Candidates include Bunn Drive, Great Road and Mount Lucas Road; verify recent construction before acting.',64,22,muted)
x=32.65
heading(x,25.85,'04','WHAT SHOULD PRINCETON DO?')
para(x,24.8,'Use the portfolio as a shortlist for engineering and community review. Evaluate connected groups of projects, rather than ranking each street in isolation.',61,27)
heading(x,22.45,'05','TWO TRADE-OFFS MATTER')
txt(x,21.4,'Connectivity is not directness.',29,teal,'bold')
para(x,20.7,'When low-stress routes must be no more than 1.5× the shortest route, connectivity at $500k is 59.3% for the optimizer versus 57.6% for the 2017 plan. At a 2 km budget, the plan leads: 59.5% vs. 57.3%.',61,26)
txt(x,17.8,'The objective changes who benefits.',29,teal,'bold')
para(x,17.05,'At $500k, maximizing destination-pair connectivity newly links 1,858 residents to an essential service. Prioritizing currently underserved residents links 4,805. These are different portfolios.',61,26)
heading(x,14.2,'06','HONEST LIMITATIONS')
para(x,13.2,'• Crossing stress is not modeled: connectivity may be overstated.\n• A 150 m last-block allowance strongly affects results: today’s connectivity falls to 39.4% without it.\n• Data may miss recent facilities; street conditions have not been field-verified.\n• Costs are illustrative and exclude design, utilities and right-of-way. Feasibility is not assessed.\n• We model potential connections, not ridership, crash reduction or guaranteed safety.',61,25)
box(x-.15,4.1,13.8,2.3,'#e5f2ef')
para(x+.2,6.15,'EXPLORE THE TOOL\nInteractive map, budget scenarios and a tool-backed AI planning assistant. Code, results and setup:',60,23)
txt(x+.2,4.65,'github.com/vhparikh/CEE420-Final',23,teal,'bold')
# Footer
box(0,0,48,2.65,navy)
txt(1.25,2.3,'SOURCES & REPRODUCIBILITY',22,'#bfe7e2','bold')
para(1.25,1.85,'DVRPC LTS; © OpenStreetMap contributors (ODbL); US Census 2020; Princeton Bicycle Mobility Plan (2017). Results: results/RESULTS.md and experiments.json (Nov 30, 2026). Methods, costs and limitations: docs/.',153,20,'white')
para(1.25,.85,'AI note: ChatGPT and Claude supported research, code and drafting; Codex assembled this poster from repository outputs. Student verification is pending in docs/AI_USAGE.md. Exploratory planning scenarios; not an engineering or safety assessment.',155,19,'white')
fig.savefig(OUT/'princeton_bike_network_poster.pdf',dpi=220,metadata={'Title':'Connecting Princeton','Author':'Diya Hundiwala and Vatsal Parikh'})
fig.savefig(OUT/'princeton_bike_network_poster_preview.png',dpi=40)
plt.close(fig)
print(OUT/'princeton_bike_network_poster.pdf')
