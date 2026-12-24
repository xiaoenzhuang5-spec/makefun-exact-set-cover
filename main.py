import sys
sys.setrecursionlimit(10000)

def solve_one(U, masks_in):
    full = (1 << U) - 1
    masks = list({m for m in masks_in if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    masks.sort(key=lambda m: -m.bit_count())
    keep = []
    for m in masks:
        for k in keep:
            if m & ~k == 0:
                break
        else:
            keep.append(m)
    masks = keep
    M = len(masks)
    cover = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            cover[b.bit_length() - 1].append(i)
            mm ^= b
    co = [0] * U
    for e in range(U):
        c = 0
        for i in cover[e]:
            c |= masks[i]
        co[e] = c
    maxsize = masks[0].bit_count()

    def greedy(power):
        uncovered = full
        cnt = 0
        while uncovered:
            best_i = 0
            best_s = -1
            for i in range(M):
                g = (masks[i] & uncovered).bit_count()
                s = g * g if power == 2 else g
                if s > best_s:
                    best_s = s
                    best_i = i
            uncovered &= ~masks[best_i]
            cnt += 1
        return cnt

    best = greedy(1)
    g2 = greedy(2)
    if g2 < best:
        best = g2

    def packing_lb(uncovered):
        blocked = 0
        cnt = 0
        u = uncovered
        while u:
            b = u & -u
            if not blocked & b:
                cnt += 1
                blocked |= co[b.bit_length() - 1]
            u ^= b
        return cnt

    if packing_lb(full) >= best:
        return best
    if (U + maxsize - 1) // maxsize >= best:
        return best

    seen = {}

    def dfs(uncovered, depth):
        nonlocal best
        if not uncovered:
            if depth < best:
                best = depth
            return
        if depth + 1 >= best:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        rem = uncovered.bit_count()
        if depth + (rem + maxsize - 1) // maxsize >= best:
            return
        if depth + packing_lb(uncovered) >= best:
            return
        chosen_opts = None
        u = uncovered
        while u:
            b = u & -u
            opts = cover[b.bit_length() - 1]
            if chosen_opts is None or len(opts) < len(chosen_opts):
                chosen_opts = opts
                if len(opts) <= 2:
                    break
            u ^= b
        cand = sorted(chosen_opts,
                      key=lambda i: -(masks[i] & uncovered).bit_count())
        tried = []
        for i in cand:
            newcov = masks[i] & uncovered
            for t in tried:
                if newcov & ~t == 0:
                    break
            else:
                tried.append(newcov)
                dfs(uncovered & ~masks[i], depth + 1)
                if depth + 1 >= best:
                    return

    dfs(full, 0)
    return best

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 1
    out = []
    for _ in range(data[0]):
        if pos + 1 >= len(data):
            break
        U = data[pos]; M = data[pos + 1]; pos += 2
        masks = []
        for _ in range(M):
            k = data[pos]; pos += 1
            m = 0
            for _ in range(k):
                m |= 1 << data[pos]; pos += 1
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
