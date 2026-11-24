"""Train an RGBA net of form G (see train/rgba_ref.py) on pictures in a cell.

usage: python3 train/rgba.py --data DIR --out PREFIX [--grid 32] [--channels 8]
                             [--hidden 64] [--octaves 8] [--steps 30000]
                             [--batch 65536] [--seed 1] [--device cuda]

DIR holds targets.json (made by killinx tools/make_targets.py): pictures,
their scalars and their boxes in the cell. Each step draws --batch points,
half anywhere in the cell and half inside a picture's box, from pictures
picked uniformly, and fits the premultiplied colour of the nearest picture
pixel (clear outside the box) with a mean squared error.

Writes PREFIX.npz (the weights: grids, w1, b1, w2, b2, w3, b3, octaves,
scalars) and PREFIX.json: the settings, the training time, and the scores
of train/rgba_ref.py at every size, with the grids as float32 and as
float16, beside the 64 px pixel table resampled three ways.
"""
import argparse
import json
import math
import pathlib
import sys
import time

import numpy as np
import torch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rgba_ref  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--data", required=True)
p.add_argument("--out", required=True)
p.add_argument("--grid", type=int, default=32)
p.add_argument("--channels", type=int, default=8)
p.add_argument("--hidden", type=int, default=64)
p.add_argument("--octaves", type=int, default=8)
p.add_argument("--steps", type=int, default=30000)
p.add_argument("--batch", type=int, default=65536)
p.add_argument("--lr", type=float, default=0.01)
p.add_argument("--seed", type=int, default=1)
p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
p.add_argument("--no-score", action="store_true")
a = p.parse_args()

torch.manual_seed(a.seed)
np.random.seed(a.seed)
dev = torch.device(a.device)
T = rgba_ref.load_targets(a.data)
P = len(T)
HM = max(t["pixels"].shape[0] for t in T)
WM = max(t["pixels"].shape[1] for t in T)
PIX = torch.zeros(P, HM, WM, 4, dtype=torch.float16)
for i, t in enumerate(T):
    h, w = t["pixels"].shape[:2]
    PIX[i, :h, :w] = torch.from_numpy(t["pixels"]).half()
PIX = PIX.to(dev)
HW = torch.tensor([t["pixels"].shape[:2] for t in T], dtype=torch.float32, device=dev)  # (P, 2) h, w
BOX = torch.tensor([t["box"] for t in T], dtype=torch.float32, device=dev)


def target(idx, xy):
    box = BOX[idx]
    hw = HW[idx]
    u = (xy[:, 0] - box[:, 0]) / (box[:, 2] - box[:, 0]) * hw[:, 1]
    v = (xy[:, 1] - box[:, 1]) / (box[:, 3] - box[:, 1]) * hw[:, 0]
    inside = (u >= 0) & (u < hw[:, 1]) & (v >= 0) & (v < hw[:, 0])
    ui = u.clamp(0, WM - 1).long()
    vi = v.clamp(0, HM - 1).long()
    out = PIX[idx, vi, ui].float()
    return out * inside[:, None]


class Net(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.grids = torch.nn.Parameter(torch.randn(P, a.grid, a.grid, a.channels) * 0.1)
        fin = a.channels + 2 + 4 * a.octaves
        self.l1 = torch.nn.Linear(fin, a.hidden)
        self.l2 = torch.nn.Linear(a.hidden, a.hidden)
        self.l3 = torch.nn.Linear(a.hidden, 4)

    def forward(self, idx, xy):
        g = a.grid
        u = xy[:, 0].clamp(0, 1) * (g - 1)
        v = xy[:, 1].clamp(0, 1) * (g - 1)
        i0 = u.floor().clamp(max=g - 2).long()
        j0 = v.floor().clamp(max=g - 2).long()
        fu = (u - i0)[:, None]
        fv = (v - j0)[:, None]
        G = self.grids
        lat = (G[idx, j0, i0] * (1 - fu) * (1 - fv) + G[idx, j0, i0 + 1] * fu * (1 - fv) +
               G[idx, j0 + 1, i0] * (1 - fu) * fv + G[idx, j0 + 1, i0 + 1] * fu * fv)
        x = xy[:, :1]
        y = xy[:, 1:]
        f = [lat, x * 2 - 1, y * 2 - 1]
        for o in range(a.octaves):
            w = 2 * math.pi * 2 ** o
            f += [torch.sin(w * x), torch.sin(w * y), torch.cos(w * x), torch.cos(w * y)]
        h = torch.relu(self.l1(torch.cat(f, 1)))
        h = torch.relu(self.l2(h))
        return self.l3(h)


net = Net().to(dev)
opt = torch.optim.Adam([
    {"params": [net.grids], "lr": a.lr},
    {"params": list(net.l1.parameters()) + list(net.l2.parameters()) + list(net.l3.parameters()), "lr": a.lr / 5},
])
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=[a.lr, a.lr / 5], total_steps=a.steps, pct_start=0.05)
start = time.time()
log = []
for step in range(a.steps):
    idx = torch.randint(0, P, (a.batch,), device=dev)
    xy = torch.rand(a.batch, 2, device=dev)
    half = a.batch // 2
    box = BOX[idx[half:]]
    xy[half:] = box[:, :2] + xy[half:] * (box[:, 2:] - box[:, :2])
    out = net(idx, xy)
    loss = torch.mean((out - target(idx, xy)) ** 2)
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    sched.step()
    if step % 1000 == 0 or step == a.steps - 1:
        log.append([step, float(loss), round(time.time() - start, 1)])
        print(json.dumps({"step": step, "loss": float(loss), "s": round(time.time() - start, 1)}), flush=True)
train_s = time.time() - start

W = {
    "grids": net.grids.detach().cpu().numpy().astype(np.float32),
    "w1": net.l1.weight.detach().cpu().numpy(), "b1": net.l1.bias.detach().cpu().numpy(),
    "w2": net.l2.weight.detach().cpu().numpy(), "b2": net.l2.bias.detach().cpu().numpy(),
    "w3": net.l3.weight.detach().cpu().numpy(), "b3": net.l3.bias.detach().cpu().numpy(),
    "octaves": np.int32(a.octaves),
    "scalars": np.array([t["scalar"] for t in T], np.uint32),
}
np.savez(a.out + ".npz", **W)
params = int(sum(v.size for k, v in W.items() if k not in ("octaves", "scalars")))
doc = {"settings": vars(a), "parameters": params,
       "bytes_float16_grids": int(W["grids"].size * 2 + (params - W["grids"].size) * 4),
       "train_seconds": round(train_s, 1), "log": log}
if not a.no_score:
    W16 = dict(W, grids=W["grids"].astype(np.float16).astype(np.float32))
    drawers = {
        "net-f32": lambda i, t, n: rgba_ref.net_draw(W, i, n),
        "net-f16": lambda i, t, n: rgba_ref.net_draw(W16, i, n),
        **rgba_ref.pixel_table_drawers(),
    }
    doc["scores"] = rgba_ref.score(T, drawers)
pathlib.Path(a.out + ".json").write_text(json.dumps(doc, indent=1) + "\n")
print(json.dumps({k: doc[k] for k in ("parameters", "bytes_float16_grids", "train_seconds")}))
if "scores" in doc:
    for name, s in doc["scores"].items():
        print(name.ljust(16), " ".join(f"{n}:{v:6.2f}" for n, v in s.items()))
