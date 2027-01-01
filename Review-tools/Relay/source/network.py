import numpy as np,torch
from torch import nn
from pathlib import Path
from sections import sections
D=Path(__file__).resolve().parents[1]
class Net(nn.Module):
 def __init__(self):
  super().__init__()
  def block(a,b,s=1):return nn.Sequential(nn.Conv2d(a,b,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU())
  self.net=nn.Sequential(block(3,12),block(12,16,2),block(16,24),block(24,32,2),block(32,32),nn.AvgPool2d(2),nn.Flatten(),nn.Dropout(.25),nn.Linear(288,1))
 def forward(self,x):return self.net(x).flatten()
def normalize(x):
 x=x.float()
 return (x-x.mean((1,2,3),keepdim=True))/x.std((1,2,3),keepdim=True).clamp_min(6.)
def network(file):
 model=Net()
 with np.load(file,allow_pickle=False) as w:model.load_state_dict({k:torch.from_numpy(w[k]) for k in w.files})
 return model.eval().to(memory_format=torch.channels_last)
@torch.inference_mode()
def score(model,images,views=4):
 results=[]
 for j in range(0,len(images),384):
  z=normalize(torch.as_tensor(images[j:j+384])).contiguous(memory_format=torch.channels_last)
  pred=torch.stack([model(z.flip(dims) if dims else z) for dims in [[],[2,1],[3,1],[2,3]][:views]]).mean(0)
  results.append(pred.cpu().numpy())
 return np.concatenate(results)
