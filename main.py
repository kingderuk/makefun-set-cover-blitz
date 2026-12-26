def solve_one(U,sets):
    full=(1<<U)-1;union=0
    for s in sets:union|=s
    if union!=full:return -1
    sets=sorted(set(s for s in sets if s),key=int.bit_count,reverse=True)
    kept=[]
    for s in sets:
        for t in kept:
            if s&t==s:break
        else:kept.append(s)
    sets=kept
    if sets[0]==full:return 1
    deg=[0]*U
    for s in sets:
        m=s
        while m:b=m&-m;deg[b.bit_length()-1]+=1;m^=b
    # relabel elements by degree ascending
    order_e=sorted(range(U),key=lambda e:deg[e])
    pos=[0]*U
    for i,e in enumerate(order_e):pos[e]=i
    rsets=[]
    for s in sets:
        r=0;m=s
        while m:b=m&-m;r|=1<<pos[b.bit_length()-1];m^=b
        rsets.append(r)
    sets=rsets
    cover=[[] for _ in range(U)]
    for s in sets:
        m=s
        while m:b=m&-m;cover[b.bit_length()-1].append(s);m^=b
    neigh=[0]*U
    for e in range(U):
        n=0
        for s in cover[e]:n|=s
        neigh[e]=n
    # beam UB width 24
    states={full};ub=0
    while 0 not in states:
        cand={}
        for u in states:
            for s in sets:
                if s&u:
                    v=u&~s;cand[v]=v.bit_count()
        if 0 in cand:ub+=1;break
        states=set(sorted(cand,key=cand.get)[:4]);ub+=1
    maxsz=max(s.bit_count() for s in sets)
    def pack(unc):
        p=0;rem=unc
        while rem:
            e=(rem&-rem).bit_length()-1;p+=1;rem&=~neigh[e]
        return p
    lb=max((U+maxsz-1)//maxsz,pack(full))
    if lb>=ub:return ub
    failed={}
    def dfs(unc,k):
        if not unc:return True
        if k==0:return False
        if unc.bit_count()>k*maxsz:return False
        p=0;rem=unc
        while rem:
            p+=1
            if p>k:return False
            rem&=~neigh[(rem&-rem).bit_length()-1]
        prev=failed.get(unc,-1)
        if prev>=k:return False
        lst=cover[(unc&-unc).bit_length()-1]
        if k==1:
            for s in lst:
                if s&unc==unc:return True
            failed[unc]=k;return False
        for s in lst:
            if dfs(unc&~s,k-1):return True
        if k>prev:failed[unc]=k
        return False
    for k in range(lb,ub):
        if dfs(full,k):return k
    return ub

import os
inp=os.environ.get('MAKEFUN_INPUT_DIR','/input')
out=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
name=os.listdir(inp)[0]
nums=list(map(int,open(os.path.join(inp,name),'rb').read().split()))
i=1;ans=[]
for _ in range(nums[0]):
    U=nums[i];M=nums[i+1];i+=2;sets=[]
    for _ in range(M):
        k=nums[i];i+=1;mask=0
        for j in range(i,i+k):mask|=1<<nums[j]
        i+=k;sets.append(mask)
    ans.append(str(solve_one(U,sets)))
os.makedirs(out,exist_ok=True)
with open(os.path.join(out,name.rsplit('.',1)[0]+'.out'),'w') as f:
    f.write('\n'.join(ans)+'\n')
