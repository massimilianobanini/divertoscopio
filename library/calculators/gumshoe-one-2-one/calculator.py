"""Calcoli circoscritti: nessun tiro generato, nessuna mutazione dello stato.
Consulta README e LICENSE-NOTICE locali.
"""
from fractions import Fraction
from collections import Counter
from itertools import product

def band(total,hold,advance):
    if any(type(x) is not int for x in (total,hold,advance)) or hold>=advance:raise ValueError('soglie')
    return 'advance' if total>=advance else 'hold' if total>=hold else 'setback'

def challenge(dice,modifier,hold,advance,allowed):
    dice=tuple(dice)
    if type(allowed) is not int or allowed<1 or allowed>6 or not 1<=len(dice)<=allowed or any(type(d) is not int or not 1<=d<=6 for d in dice) or type(modifier) is not int:raise ValueError('dati')
    # Stop and reject excess rolls once Advance was reached; do not generate or grant cards.
    for i in range(1,len(dice)):
        if band(sum(dice[:i])+modifier,hold,advance)=='advance':raise ValueError('tiro eccedente')
    t=sum(dice)+modifier;result=band(t,hold,advance)
    return {'total':t,'band':result,'unused':allowed-len(dice),'advance_with_unused':result=='advance' and len(dice)<allowed}

def fixed_distribution(count,modifier,hold,advance):
    if type(count) is not int or not 1<=count<=6 or type(modifier) is not int:raise ValueError('dati')
    c=Counter(band(sum(d)+modifier,hold,advance) for d in product(range(1,7),repeat=count))
    return {k:Fraction(c[k],6**count) for k in ('setback','hold','advance')}
