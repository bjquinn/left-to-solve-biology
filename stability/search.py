"""Optional exact searches. Generated files go to the specified new folder."""
import sys
from collections import deque
from pathlib import Path
import lzma
import struct

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import SOURCE, SINK, N, METHODS, targets, graph


def solve(edges, L, H):
    S, Z = SOURCE, SINK
    adj = [[] for _ in range(N+2)]
    arcs = []
    for u, v, cap in edges:
        j = len(arcs)
        adj[u].append(j)
        adj[v].append(j+1)
        arcs.extend([[v,cap,cap], [u,0,0]])
    def levels():
        lv=[-1]*(N+2);lv[S]=0
        q=deque([S])
        while q:
            u=q.popleft()
            for j in adj[u]:
                v,c,_=arcs[j]
                if c and lv[v]<0:
                    lv[v]=lv[u]+1;q.append(v)
        return lv
    def push(a,c):
        if a==Z:return c
        while idx[a]<len(adj[a]):
            j=adj[a][idx[a]]
            u,m,_=arcs[j]
            if m>0 and lv[u]==lv[a]+1:
                f=push(u,min(c,m))
                if f:
                    arcs[j][1]-=f
                    arcs[j^1][1]+=f
                    return f
            idx[a]+=1
        return 0
    ans=0
    while True:
        lv=levels()
        if lv[Z]==-1:break
        idx=[0]*(N+2)
        while True:
            f=push(S,10**15)
            if not f:break
            ans+=f

    table = bytes(H[x] if lv[x] >= 0 else L[x] for x in range(N))
    values = [a[1] for a in arcs[1::2]]
    return table, ans, struct.pack("<"+"Q"*len(values), *values)


def main():
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    out.mkdir()
    for w in (16, 8):
        low, high = targets(w)
        print("domains",w,sum(i != j for i, j in zip(low,high)),flush=True)
        for width, metric in METHODS:
            if width != w:
                continue
            tables, cert = [], []
            for b in (1, 2, 3):
                constant, edges = graph(w, metric, b, low, high)
                table, flow, rec = solve(edges, low, high)
                tables.append(table)
                cert.append(rec)
                print(w,metric,b,len(edges),constant,flow,constant+flow,flush=True)
            name = f"{w}-{metric}"
            (out/(name+".bin")).write_bytes(b"".join(tables))
            (out/(name+".xz")).write_bytes(lzma.compress(b"".join(cert)))


if __name__ == "__main__":
    main()
