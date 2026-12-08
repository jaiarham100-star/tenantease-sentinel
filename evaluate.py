import json, random
from pathlib import Path
from datetime import datetime,timedelta
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support,accuracy_score
from engine import analyze
R=Path(__file__).parent
# Separately authored phrases, not sampled from training strings. Synthetic scenario labels are assigned by construction.
phrases={'water':['shower has barely any flow','pani band ho gaya','kitchen faucet is completely dry','water has stopped upstairs'],'electric':['entire room went dark','bijli chali gayi','all wall outlets dead','power keeps cutting out'],'drain':['bathroom wastewater pooling','nali blocked again','dirty water coming back up','sink will not empty']}
rng=random.Random(42); rows=[]
for day in range(12):
 for j,(cat,ps) in enumerate(phrases.items()):
  for k in range(3):
   unit=str((k+1)*100+2) if cat!='electric' else str(300+k+1)
   rows.append(dict(id=f'E{len(rows)}',building='Shanti',unit=unit,timestamp=(datetime(2026,11,1)+timedelta(days=day,hours=j*2,minutes=k*9)).isoformat(),text=rng.choice(ps),category_truth=cat,incident=f'{day}-{j}'))
  rows.append(dict(id=f'E{len(rows)}',building='Shanti',unit='401' if cat!='electric' else '501',timestamp=(datetime(2026,11,1)+timedelta(days=day,hours=j*2,minutes=5)).isoformat(),text=rng.choice(ps),category_truth=cat,incident=f'{day}-{j}-separate'))
  if day%3==0: rows.append(dict(id=f'E{len(rows)}',building='Shanti',unit='402' if cat!='electric' else '305',timestamp=(datetime(2026,11,1)+timedelta(days=day,hours=j*2,minutes=12)).isoformat(),text=rng.choice(ps),category_truth=cat,incident=f'{day}-{j}-ambiguous'))
df=pd.DataFrame(rows); df.to_csv(R/'data/evaluation.csv',index=False)
classified,inc,pairs,g=analyze(df); labels=df.set_index('id').incident.to_dict(); cats=classified.set_index('id').category.to_dict(); buildings=df.set_index('id').building.to_dict(); pairs=pairs[pairs.minutes<=60].copy(); y=[labels[a]==labels[b] for a,b in zip(pairs.a,pairs.b)]
results=[]
for name,pred in [('Text similarity ≥ 0.35',pairs.text_score>=.35),('Category + time', [cats[a]==cats[b] and buildings[a]==buildings[b] for a,b in zip(pairs.a,pairs.b)]),('Topology + ML + time',pairs.match)]:
 p,r,f,_=precision_recall_fscore_support(y,pred,average='binary',zero_division=0); results.append(dict(method=name,precision=round(p,3),recall=round(r,3),f1=round(f,3),pairs=len(y)))
obj=dict(reports=len(df),positive_pairs=sum(y),category_accuracy=round(accuracy_score(df.category_truth,classified.category),3),results=results,note='Synthetic, separately authored phrases; repeated templates and assumed topology limit external validity. Ambiguous same-asset independent incidents included. Pair metrics restricted to 60-minute candidates; not cluster metrics.')
(R/'data/results.json').write_text(json.dumps(obj,indent=2)); print(obj)
