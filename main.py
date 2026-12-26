def solve_one(U, sets):
    if U == 0:
        return 0
    full = (1 << U) - 1
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    sets = sorted(set(s for s in sets if s), key=int.bit_count, reverse=True)
    kept = []
    for s in sets:
        for t in kept:
            if s & t == s:
                break
        else:
            kept.append(s)
    sets = kept
    if sets[0] == full:
        return 1
    deg = [0] * U
    for s in sets:
        m = s
        while m:
            b = m & -m
            deg[b.bit_length() - 1] += 1
            m ^= b
    # relabel elements by degree ascending: lowest set bit = rarest element
    order_e = sorted(range(U), key=lambda e: deg[e])
    pos = [0] * U
    for i, e in enumerate(order_e):
        pos[e] = i
    rsets = []
    for s in sets:
        r = 0
        m = s
        while m:
            b = m & -m
            r |= 1 << pos[b.bit_length() - 1]
            m ^= b
        rsets.append(r)
    sets = rsets
    cover = [[] for _ in range(U)]
    neigh = [0] * U
    for s in sets:
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            m ^= b
            cover[e].append(s)
            neigh[e] |= s
    # negated masks: child = unc & ~s becomes unc & cover_not, pack step likewise
    nneigh = [~n for n in neigh]
    cover_not = [[~s for s in lst] for lst in cover]
    maxsz = sets[0].bit_count()

    def pack(unc):
        p = 0
        rem = unc
        while rem:
            p += 1
            rem &= nneigh[(rem & -rem).bit_length() - 1]
        return p

    lb = max(pack(full), -(-U // maxsz))
    # greedy upper bound
    unc = full
    ub = 0
    while unc:
        best = 0
        bestv = -1
        for s in sets:
            v = (s & unc).bit_count()
            if v > bestv:
                bestv = v
                best = s
        unc &= ~best
        ub += 1
    # beam width 2 only when it can plausibly close the gap
    if ub - lb <= 2 and ub > lb:
        states = [full]
        b = 0
        while True:
            cand = set()
            for u in states:
                for s in sets:
                    if s & u:
                        cand.add(u & ~s)
            b += 1
            if 0 in cand:
                break
            if b >= ub:
                break
            states = sorted(cand, key=int.bit_count)[:2]
        if b < ub:
            ub = b
    if lb >= ub:
        return ub
    failed = {}

    def dfs(unc, k, cover=cover, cover_not=cover_not, nneigh=nneigh,
            failed=failed, maxsz=maxsz):
        # packing lower bound, early exit
        p = 0
        rem = unc
        while rem:
            p += 1
            if p > k:
                return False
            rem &= nneigh[(rem & -rem).bit_length() - 1]
        prev = failed.get(unc, -1) if k >= 5 else -1
        if prev >= k:
            return False
        e = (unc & -unc).bit_length() - 1
        if k == 1:
            for ns in cover_not[e]:
                if not unc & ns:
                    return True
            return False
        lim = (k - 1) * maxsz
        if k >= 5:
            # children filtered by size bound, dominated children dropped
            ch = []
            for ns in cover_not[e]:
                c = unc & ns
                pc = c.bit_count()
                if pc <= lim:
                    ch.append((pc, c))
            ch.sort()
            keptc = []
            for pc, c in ch:
                for kc in keptc:
                    if kc | c == c:
                        break
                else:
                    keptc.append(c)
            for c in keptc:
                if not c or dfs(c, k - 1):
                    return True
        else:
            for ns in cover_not[e]:
                c = unc & ns
                if c.bit_count() <= lim and (not c or dfs(c, k - 1)):
                    return True
        if k >= 5 and k > prev:
            failed[unc] = k
        return False

    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


import os
inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
name = os.listdir(inp)[0]
nums = list(map(int, open(os.path.join(inp, name), 'rb').read().split()))
i = 1
ans = []
for _ in range(nums[0]):
    U = nums[i]
    M = nums[i + 1]
    i += 2
    sets = []
    for _ in range(M):
        k = nums[i]
        i += 1
        mask = 0
        for j in range(i, i + k):
            mask |= 1 << nums[j]
        i += k
        sets.append(mask)
    ans.append(str(solve_one(U, sets)))
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, name.rsplit('.', 1)[0] + '.out'), 'w') as f:
    f.write('\n'.join(ans) + '\n')
