import json, subprocess, sys

h6 = {int(k): v for k, v in json.load(open('work/exact_h_t6.json')).items()}
h7 = {int(k): v for k, v in json.load(open('work/exact_h_t7.json')).items()}

def S(h, a, b):
    return sum(h[r] for r in range(a, b + 1)) if b >= a else 0.0

OH = 63.0
# Brute force simple combinations and evaluate clean placement on integer pages with generous margins:
# T6: 3 parts, part1 on p17 (start y ~111.5), part2 on p18 top, part3 on p19 top.
# T7: part1 on p19 after intro, parts 2..5 each on pages 20..23 top (1 part per page) or allow last part after part4 if fits? No: 1 per page on 20..23.
def find_c7(t1, cap_b):
    pos = t1 + 1
    found = None
    def dfs(p, left, acc):
        nonlocal found
        if found is not None:
            return
        if left == 1:
            bh_last = S(h7, p, 114) + OH
            if bh_last <= cap_b and bh_last > 150:
                found = acc + [114]
            return
        for cut in range(min(114 - left * 2, p + 75), p, -1):
            bh = S(h7, p, cut) + OH
            if bh > cap_b:
                continue
            if bh < 400 and left < 4:
                continue
            rem_h = S(h7, cut + 1, 114) + (left - 1) * OH
            if rem_h > (left - 1) * cap_b:
                continue
            dfs(cut + 1, left - 1, acc + [cut])
            if found is not None:
                return
    dfs(pos, 4, [t1])
    return found[:-1] if found else None

best = []
for k1 in range(40, 48):
    b1 = OH + S(h6, 1, k1)
    if 111.5 + b1 > 772:
        continue
    for k2 in range(80, 104):
        b2 = OH + S(h6, k1 + 1, k2)
        if 56.7 + b2 > 770:
            continue
        b3 = OH + S(h6, k2 + 1, 114)
        if b3 > 725:
            continue
        if (56.7 + b2) + b3 <= 775:
            continue
        p3_end_y = 56.7 + b3
        y_intro_end = p3_end_y + 175.0
        for t1 in range(5, 22):
            bt71 = OH + S(h7, 1, t1)
            if y_intro_end + bt71 > 766:
                continue
            for cap_b in range(700, 724, 1):
                c7 = find_c7(t1, cap_b)
                if c7 is not None:
                    bounds = list(zip([1] + c7, c7 + [114]))
                    blocks = [round(OH + S(h7, a, b), 1) for a, b in bounds]
                    maxb = max(blocks[1:])
                    best.append((maxb, -b1, k1, k2, c7, blocks, round(y_intro_end, 1), round(p3_end_y, 1)))
                    break

best.sort(key=lambda x: x[0])
print('candidates found:', len(best))
for b in best[:10]:
    print(b)

if best:
    chosen = best[0]
    _, _, k1, k2, c7, blocks, _, _ = chosen
    c6 = [k1, k2]
    import json as _json
    _json.dump({'c6': c6, 'c7': c7, 'blocks7': blocks}, open('work/chosen_cuts.json', 'w'))
    print('CHOSEN c6:', c6, 'c7:', c7)
    s6 = '6:' + ','.join(map(str, c6))
    s7 = '7:' + ','.join(map(str, c7))
    subprocess.run([sys.executable, 'work/apply_splits.py', 'work/original.docx', 'work/split3.docx', 'work/norm3.docx', s6, s7], check=True)
