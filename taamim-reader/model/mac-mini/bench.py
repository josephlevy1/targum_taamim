import torch,torch.nn as nn,torch.nn.functional as F,time,sys
dev=sys.argv[1]
def b(i,o): return [nn.Conv2d(i,o,3,padding=1,bias=False),nn.BatchNorm2d(o),nn.ReLU(),nn.MaxPool2d(2)]
m=nn.Sequential(*b(1,16),*b(16,32),*b(32,64),nn.Flatten(),nn.Dropout(.25),nn.LazyLinear(96),nn.ReLU(),nn.Dropout(.2),nn.Linear(96,16)).to(dev)
X=(torch.rand(4096,1,70,68)>.8).float().to(dev);Y=torch.randint(0,16,(4096,)).to(dev);m(X[:2])
o=torch.optim.AdamW(m.parameters(),2e-3)
def run(n):
    for s in range(n):
        j=torch.randint(0,4096,(128,)).to(dev);l=F.cross_entropy(m(X[j]),Y[j]);o.zero_grad();l.backward();o.step()
    l.item()
run(20);t=time.time();run(300);print(dev,'ms per step',(time.time()-t)/300*1000)
if dev=='mps': print('mps driver MB',torch.mps.driver_allocated_memory()/1e6)
