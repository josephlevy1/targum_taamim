# python3 btrain.py name arch epochs threads [pages-expr]   trains on every page except 60-75, tests on 60-75
import sys,os,glob,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
import train as T; from train import UP,DN,HW
NC=22; H,W=UP+DN,2*HW; TEST=set(range(60,76))
class R18(nn.Module):
    def __init__(s,pre=True):
        super().__init__(); import timm
        m=timm.create_model('resnet18',pretrained=False)
        if pre: m.load_state_dict(torch.load('/tmp/taam/w/r18.pt',map_location='cpu'))
        # one channel, stride-1 pooling so small marks survive, last stage dropped
        s.c=nn.Conv2d(1,64,7,2,3,bias=False); s.c.weight.data=m.conv1.weight.data.sum(1,keepdim=True); s.b=nn.Sequential(m.bn1,m.act1,m.maxpool,m.layer1,m.layer2,m.layer3); s.f=nn.Sequential(nn.Flatten(),nn.Dropout(.3),nn.LazyLinear(NC))
    def forward(s,x): return s.f(s.b(s.c((x-.15)/.25)))
def wide(w=32):
    def b(i,o): return [nn.Conv2d(i,o,3,padding=1,bias=False),nn.BatchNorm2d(o),nn.ReLU(),nn.MaxPool2d(2)]
    return nn.Sequential(*b(1,w),*b(w,2*w),*b(2*w,4*w),*b(4*w,4*w),nn.Flatten(),nn.Dropout(.25),nn.LazyLinear(192),nn.ReLU(),nn.Dropout(.2),nn.Linear(192,NC))
def make(a): m={'small':lambda:T.net(NC),'wide':wide,'r18':R18,'r18s':lambda:R18(False)}[a](); m(torch.zeros(2,1,H,W)); return m.to(memory_format=torch.channels_last)
def load(pages):
    X=[];Y=[];P=[]
    for p in pages:
        if p in TEST or not os.path.exists(f'crops/{p}.npz'): continue
        z=np.load(f'crops/{p}.npz'); X.append(z['X']);Y.append(z['y']);P+=[p]*len(z['y'])
    return torch.tensor(np.concatenate(X))[:,None],torch.tensor(np.concatenate(Y)).long(),np.array(P)
def aug(x):
    n=len(x); dx,dy=np.random.randint(3,10),np.random.randint(3,10); x=x[:,:,dy:dy+H,dx:dx+W].float()/255
    if np.random.random()<.7:   # small turn, slant and size change
        a,sh,s=np.random.uniform(-.06,.06),np.random.uniform(-.08,.08),np.random.uniform(.92,1.1); t=torch.tensor([[s,a+sh,0],[-a,s,0]],dtype=torch.float32)[None].expand(n,2,3); x=F.grid_sample(x,F.affine_grid(t,x.shape,align_corners=False),align_corners=False)
    return (x*(.7+.6*torch.rand(n,1,1,1))+.04*torch.randn_like(x)).clamp(0,1).to(memory_format=torch.channels_last)
@torch.no_grad()
def pred(m,X):
    m.eval()
    with torch.autocast('cpu',torch.bfloat16): return torch.cat([torch.stack([F.softmax(m((x[:,:,6:6+H,6+d:6+d+W].float()/255).to(memory_format=torch.channels_last)).float(),1) for d in(-2,0,2)]).mean(0) for x in X.split(512)])
if __name__=='__main__':
    name,arch,ep,th=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); pages=eval(sys.argv[5]) if len(sys.argv)>5 else range(10,711)
    torch.set_num_threads(th); torch.set_flush_denormal(True); torch.manual_seed(0); np.random.seed(0)
    X,Y,P=load(pages); print(len(Y),'letters from',len(set(P)),'pages',torch.bincount(Y,minlength=NC).tolist(),flush=True)
    m=make(arch); lr=1.2e-3 if arch=='r18' else 4e-3; bs=128; opt=torch.optim.AdamW(m.parameters(),lr,weight_decay=2e-2)
    ns=ep*(len(Y)//bs+1); sch=torch.optim.lr_scheduler.OneCycleLR(opt,lr,total_steps=ns+5,pct_start=.2); keep=torch.ones(len(Y),dtype=bool); e0=0; ck=f'ck_{name}.pt'
    if os.path.exists(ck): z=torch.load(ck,weights_only=False); m.load_state_dict(z['m']);opt.load_state_dict(z['o']);sch.load_state_dict(z['s']);keep=z['k'];e0=z['e']+1; print('resume at',e0)
    t=time.time(); n=0
    for e in range(e0,ep):
        m.train(); I=torch.nonzero(keep)[:,0]; I=I[torch.randperm(len(I))]; bad=[]; tot=0
        for j in I.split(bs):
            if len(j)<2: continue
            x=aug(X[j])
            with torch.autocast('cpu',torch.bfloat16): o=m(x)
            l=F.cross_entropy(o.float(),Y[j],label_smoothing=.05); opt.zero_grad(); l.backward(); opt.step(); sch.step(); tot+=l.item(); n+=1
            if n==20: print('ms/step',round((time.time()-t)/20*1000),'steps',ns,flush=True)
        if e==ep//2:   # labels the half-trained model firmly contradicts are most likely scribe/text differences or bad cuts
            q=pred(m,X); py=q[torch.arange(len(Y)),Y]; mx,am=q.max(1); d=(py<.03)&(mx>.85); n_=torch.bincount(Y,minlength=NC).clamp(min=1); d&=(torch.bincount(Y[d],minlength=NC)/n_<.12)[Y]; keep=~d; print('dropped labels',int(d.sum()),torch.bincount(Y[d],minlength=NC).tolist(),flush=True)
        torch.save(dict(m=m.state_dict(),o=opt.state_dict(),s=sch.state_dict(),k=keep,e=e),ck); print(e,round(tot/(len(I)/bs),3),round(time.time()-t),'s',flush=True)
    import vtrain; L,res,XT,YT,he,pg=vtrain.data(); np.savez(f'bp_{name}.npz',p=pred(m,XT).numpy()); torch.save(m.state_dict(),f'bm_{name}.pt'); print('done',flush=True)
