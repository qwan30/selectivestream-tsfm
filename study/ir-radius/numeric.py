"""Integer enclosures for linear-gain nDCG and strict signs of edited pairs."""
import itertools
import time
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from math import gcd


@lru_cache
def scale_weights(precision=40):
    scale = 10**precision
    with localcontext() as ctx:
        ctx.prec = precision + 20
        two = Decimal(2).ln()
        weights = tuple(int((scale*two/Decimal(i).ln()).to_integral_value()) for i in range(2,12))
    # Decimal.ln is correctly rounded. The 20 guard digits bound the error
    # of the unrounded scaled quotient by < 1e-17, hence <1 after rounding.
    return scale, weights


def vectors(topics, edits):
    changes = {}
    for q, doc, grade in edits:
        if (q,doc) in changes:
            raise ValueError("a cell can only be edited once")
        changes[q,doc] = grade
    terms = []
    seen = set()
    for topic in topics:
        grades = topic["grades"].copy()
        for (q,doc), g in changes.items():
            if q == topic["qid"]:
                if g not in topic["alts"].get(doc,()) or g == grades[doc]:
                    raise ValueError("not an observed alternative")
                grades[doc] = g
                seen.add((q,doc))
        ranks = []
        for which in ("a","b"):
            vals = [grades.get(x,0) for x in topic[which][:10]]
            ranks.append(vals+[0]*(10-len(vals)))
        ideal = sorted(grades.values(),reverse=True)[:10]
        if any(ideal):
            terms.append((tuple(a-b for a,b in zip(*ranks)), tuple(ideal+[0]*(10-len(ideal)))))
    if seen!=set(changes):
        raise ValueError("unknown edit topic")
    return terms


def coefficients(values):
    # Six times the rank coefficients, combining discounts at powers of 2 and 3.
    a,b,c,d,e,f,g,h,i,j = values
    return (6*a+3*c+2*g, 6*b+3*h, 6*d, 6*e, 6*f, 6*i, 6*j)


def structural_zero(terms):
    grouped = {}
    for n,d in terms:
        den = coefficients(d)
        factor = gcd(*den)
        key = tuple(x//factor for x in den)
        num = coefficients(n)
        acc = grouped.setdefault(key,[Fraction(0)]*len(key))
        for i,x in enumerate(num):
            acc[i] += Fraction(x,factor)
    constant = Fraction()
    for den,num in grouped.items():
        first = next(i for i,x in enumerate(den) if x)
        ratio = num[first]/den[first]
        if any(ratio*x != y for x,y in zip(den,num)):
            return False
        constant += ratio
    return constant == 0


def sign(topics, edits=()):
    terms = vectors(topics, edits)
    for precision in (40,80,160,320):
        scale, w = scale_weights(precision)
        total = sum(sum(x*y for x,y in zip(n,w))*scale//sum(x*y for x,y in zip(d,w)) for n,d in terms)
        # Numerator and denominator errors are each <=30/S; true |ratio|<=1,
        # and a nonzero ideal begins at rank 1, so its surrogate is >=1.
        pad = 100*len(terms)
        if total > pad:
            return 1
        if total < -pad:
            return -1
        if precision==40 and structural_zero(terms):
            return 0
    return None


def small_exact(topics,budget,deadline):
    start = time.process_time()
    initial = sign(topics)
    cells = [(t["qid"],d,opts) for t in topics for d,opts in t["alts"].items() if opts]
    def result(status, witness, checked):
        return dict(status=status,witness=[list(e) for e in witness],
                    certificate={"boundary_exhaustion":checked},cpu_s=time.process_time()-start)
    if initial==0:
        return result("tie",[],0)
    if initial is None or len(cells)>8:
        return result("unknown",[],0)
    checked = 0
    for size in range(1,min(budget,len(cells))+1):
        ambiguous = False
        for selection in itertools.combinations(cells,size):
            for grades in itertools.product(*(c[2] for c in selection)):
                if time.process_time()>=deadline:
                    return result("unknown",[],checked)
                edits = [(q,d,g) for (q,d,_),g in zip(selection,grades)]
                direction = sign(topics,edits)
                checked += 1
                if direction == -initial:
                    return result(f"r={size}",edits,checked)
                ambiguous |= direction is None
        if ambiguous:
            return result("unknown",[],checked)
    return result(f"r>{budget}",[],checked)
