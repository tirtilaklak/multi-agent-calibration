"""Reconstruct source counts, enumerate adversaries and optimize by dynamic programming."""
import csv
import hashlib
from itertools import product
from math import lcm
from quotas import HERE, F, BUDGETS, MODES, Row, lottery, round_slots, metrics, policy, require, rows, tables


def count(n, pct):
    q = int(10 * F(pct))
    options = [x for x in range(n+1) if (2*q-1)*n <= 2000*x <= (2*q+1)*n]
    require(len(options)==1, 'ambiguous rate')
    return options[0]


def recover(ensemble, relaxed):
    path = HERE / '../../data/margins.csv'
    require(hashlib.sha256(path.read_bytes()).hexdigest() ==
            'b270e62d7194a4de3d31ce6b87c73fc7a4ce481562cbd7173584fd75538408c4', 'margins changed')
    with path.open() as file:
        for r in csv.DictReader(file):
            if r['ensemble'] != ensemble:
                continue
            n, w, c = map(int, (r['n'], r['wrong'], r['correct']))
            a = n-w-c
            u = n-count(n, r['cumulative_pct'].split()[-1])
            fw, fc = count(w, r['wrong_flag_pct']), count(c, r['correct_flag_pct'])
            empty_possible = relaxed or F(r['q_final']) < F(1801,2000)
            feasible = set()
            for bad in range(fw+1):
                for good in range(fc+1):
                    other = u-bad-good
                    # Fit other waiting cases into nonconsensus first, then unflagged consensus.
                    extra = other - min(a, other)
                    if other >= 0 and extra <= n-fw-fc-a and (not extra or empty_possible):
                        feasible.add(bad)
            require(feasible == set(range(min(feasible), max(feasible)+1)), 'gap')
            yield Row(r['domain'], fw+fc, fw, min(feasible), max(feasible))


def optimum(group, k, mode):
    """Try every feasible slot count for every subject. Scale to exact integer arithmetic."""
    total = sum(r.flags for r in group)
    scale = lcm(total, *(r.flags for r in group))
    best = [0]
    for r in group:
        def value(j):
            mass = j*(scale//r.flags)
            if mode == 'floor':
                return mass*r.low
            if mode == 'wrong_rate':
                return mass*r.wrong
            diff = mass-k*(scale//total)
            return min(diff*r.low, diff*r.high)
        values = [value(j) for j in range(min(r.flags,k)+1)]
        best = [max(best[b-j]+values[j] for j in range(max(0,b-len(best)+1), min(b+1,len(values))))
                for b in range(min(k+1,len(best)+r.flags))]
    return F(best[k], scale)


def verify_lottery(group, k):
    total = sum(r.flags for r in group)
    p = F(k,total)
    xs = lottery(group,k)
    observed = [0]*len(group)
    for offset in range(total):
        slots = list(round_slots(xs,total,offset))
        require(sum(slots)==k and all(0<=x<=r.flags for x,r in zip(slots,group)), 'bad draw')
        observed = [a+b for a,b in zip(observed,slots)]
    require(observed == [x*total for x in xs], 'biased draw')
    # A common supporting slope makes the separate maxima an upper bound at fixed sum.
    def bound(r,x):
        v = F(x,r.flags)-p
        return min(v*r.low,v*r.high)
    value = metrics(group,xs)[2]
    require(sum(bound(r,x) for r,x in zip(group,xs))==value, 'lottery gain')
    slopes = [F(v,r.flags) for r in group for v in (r.low,r.high)]
    certificates = [s*k + sum(max(bound(r,x)-s*x for x in (0,p*r.flags,r.flags))
                               for r in group) for s in slopes]
    require(min(certificates)==value, 'lottery below upper bound')
    # A common rate is a mixture of endpoint tables. No lottery can strictly beat it.
    common = max(F(r.low,r.flags) for r in group) <= min(F(r.high,r.flags) for r in group)
    require((value==0)==(common or k==0 or k==total), 'interval test')


def verify(group, k):
    verify_lottery(group,k)
    p = F(k, sum(r.flags for r in group))
    vertices = list(product(*[(r.low,r.high) for r in group]))
    for mode in MODES + ('lottery',):
        xs = lottery(group,k) if mode=='lottery' else policy(group,k,mode)
        require(sum(xs)==k and all(0<=x<=r.flags for x,r in zip(xs,group)), 'infeasible quota')
        lo, hi, delta, witness = metrics(group,xs)
        def expected(v):
            return sum(F(x*z,r.flags) for x,z,r in zip(xs,v,group))
        outcomes = [(expected(v),expected(v)-p*sum(v)) for v in vertices]
        require((lo,hi,delta)==(min(outcomes)[0],max(outcomes)[0],min(d for _,d in outcomes)), 'bounds')
        require(tuple(witness) in vertices and expected(witness)-p*sum(witness)==delta, 'witness')
        if mode=='lottery':
            continue
        value = {'floor':lo, 'advantage':delta, 'wrong_rate':expected([r.wrong for r in group])}
        require(value[mode]==optimum(group,k,mode), 'suboptimal policy')


if __name__ == '__main__':
    for name, content in tables().items():
        require((HERE / name).read_bytes()==content, 'exhibit mismatch in '+name)
    for ensemble, relaxed in product(('primary','secondary'), (False,True)):
        g = list(recover(ensemble, relaxed))
        require(g==list(rows(ensemble, relaxed)), 'inconsistent margins')
        if ensemble=='secondary' and relaxed:
            for r in g:
                mixture = (F(r.flags,5)-r.low)/(r.high-r.low)
                require(0<=mixture<=1 and (1-mixture)*r.low+mixture*r.high==F(r.flags,5),
                        '20 percent mixture not attainable')
        for k in BUDGETS:
            verify(g,k)
    # Identical subjects, one slot. No deterministic quota can guarantee a gain.
    twin = [Row(letter, 2, 1, 0, 1) for letter in 'AB']
    for k in range(5):
        verify(twin,k)
    require(metrics(twin, policy(twin,1,'advantage'))[2] == -F(1,4), 'false dominance')
    for bad in [-1,5]:
        try:
            policy(twin,bad,'floor')
        except ValueError:
            continue
        raise ValueError('accepted impossible budget')
    print('Verified margins, 60 fixed plans, 20 lotteries, all endpoint combinations, independent optima and failure cases.')
