import pickle,random
from hint import *; from hstat import words; from collections import Counter
R=words(pickle.load(open('read_mw.pkl','rb'))); R={w:r for w,r in R.items() if L[W[w][0]]['lang']=='ar'}; H=Hint(); z=pickle.load(open('hint.pkl','rb'))
for a in('m','k','kk'): getattr(H,a).update(z[a])
o={w:read(H,w,r['P']) for w,r in R.items()}; print(len(o),Counter(x[3] for x in o.values()))
random.seed(5); f=lambda t:random.sample([w for w,x in o.items() if x[3].startswith(t)],14)
pickle.dump({t:[(w,R[w]['p'],R[w]['ci'],R[w]['y'],R[w]['x0'],R[w]['x1'],o[w],CTX[w]) for w in f(t)] for t in('changed','clear')},open('hex.pkl','wb'))
