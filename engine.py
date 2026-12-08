import pandas as pd
import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics.pairwise import cosine_similarity
from itertools import combinations
TRAIN = {'water':['water pressure low','tap dry no water','paani nahi aa raha','weak flow in bathroom','water supply stopped','nal mein pani nahi','no running water'], 'electric':['power outage lights off','electricity gone','bijli nahi hai','socket no power','breaker tripped','lights flickering'], 'drain':['drain blocked sewage','toilet backing up','sink clogged','gutter overflow','nali jam hai','wastewater not draining'], 'other':['door lock broken','window stuck','paint peeling','lift noisy','broken cabinet','wall crack']}
MODEL=make_pipeline(TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4)),LogisticRegression(max_iter=1000))
MODEL.fit([s for v in TRAIN.values() for s in v],[k for k,v in TRAIN.items() for s in v])

def analyze(df, threshold=.60, window=60):
    df=df.copy().reset_index(drop=True)
    required=['id','building','unit','timestamp','text']
    if not set(required)<=set(df): raise ValueError('Required columns: '+', '.join(required))
    if df.empty or df[required].isna().any().any() or df.id.duplicated().any(): raise ValueError('Provide nonempty complete records with unique IDs.')
    df['unit']=df.unit.astype(str); df['timestamp']=pd.to_datetime(df.timestamp,utc=True,errors='raise')
    df['category']=MODEL.predict(df.text.astype(str)); df['model_score']=MODEL.predict_proba(df.text.astype(str)).max(axis=1)
    df['urgent']=df.text.str.contains(r'fire|smoke|gas smell|sparks|flood|electric shock|aag|gas leak',case=False,regex=True)
    # Demo topology: same last two digits share a water riser; electric circuits are floor-specific.
    df['asset']=[f'{b}:{c}:{u[-2:] if c in ("water","drain") else u[:-2] if c=="electric" else u}' for b,c,u in zip(df.building,df.category,df.unit)]
    try:
        sim=cosine_similarity(TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4)).fit_transform(df.text.astype(str)))
    except ValueError as exc:
        if 'empty vocabulary' not in str(exc): raise
        import numpy as np
        sim=np.eye(len(df))
    graph=nx.Graph(); graph.add_nodes_from(range(len(df))); pairs=[]
    for i,j in combinations(range(len(df)),2):
        a,b=df.iloc[i],df.iloc[j]; minutes=abs((a.timestamp-b.timestamp).total_seconds())/60
        shared=a.asset==b.asset and a.category!='other'; same=a.category==b.category
        score=.50*shared+.25*same+.15*max(0,1-minutes/window)+.10*sim[i,j]
        match=bool(a.building==b.building and minutes<=window and shared and score>=threshold)
        pairs.append(dict(a=a.id,b=b.id,score=round(score,3),text_score=float(sim[i,j]),match=match,shared_asset=shared,minutes=minutes))
        if match: graph.add_edge(i,j,weight=score)
    # Complete-link grouping prevents chains of weakly related reports.
    groups=[]
    for i in sorted(graph.nodes,key=lambda x:df.iloc[x].timestamp):
        group=next((g for g in groups if all(graph.has_edge(i,j) for j in g)),None)
        if group is None: groups.append([i])
        else: group.append(i)
    incidents=[]
    for g in groups:
        rows=df.iloc[g]; incidents.append(dict(report_ids=rows.id.astype(str).tolist(),ids=', '.join(rows.id.astype(str)),units=', '.join(rows.unit.unique()),category=rows.category.iloc[0],asset=rows.asset.iloc[0],reports=len(g),priority='Immediate human review' if rows.urgent.any() else 'Investigate shared asset' if len(g)>1 else 'Routine review',action='Follow site emergency procedure; do not delay for grouping.' if rows.urgent.any() else 'Verify asset mapping and inspect with qualified staff.' if len(g)>1 else 'Review individual report; verify missing context.'))
    return df,pd.DataFrame(incidents),pd.DataFrame(pairs),graph
