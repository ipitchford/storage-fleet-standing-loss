"""Exact and certified ratio-first storage compiler.

All model construction uses Fraction. Floating-point maps are used only in
the separately audited numerical optimisation experiment.
"""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from canonical import Store, Reduction, reduce_common_ratio


def simplest_fraction(lo:F,hi:F)->F:
    """Least-denominator positive rational in a CLOSED interval.

    Ties use least numerator. Classical continued-fraction recursion.
    """
    lo,hi=F(lo),F(hi)
    if not 0<lo<=hi:
        raise ValueError('Require 0<lo<=hi')
    a=lo.numerator//lo.denominator
    if lo.denominator==1:
        return lo
    if a < hi.numerator//hi.denominator:
        return F(a+1)
    return F(a)+1/simplest_fraction(1/(hi-a),1/(lo-a))


def load_inventory():
    with (ROOT/'data/baseline/data/eia860_2025_operating_batteries.csv').open() as f:
        return list(csv.DictReader(f))


def make_stores(rows,minutes=60,eta=F(1),soc='heterogeneous',usable=F(1)):
    dt=F(minutes,60);eta=F(eta);usable=F(usable)
    stores=[]
    for row in rows:
        E=F(row['energy_mwh'])*usable
        if soc=='half':
            fraction=F(1,2)
        elif soc=='heterogeneous':
            raw=f"storage-20261208:{row['plant_code']}:{row['generator_id']}".encode()
            fraction=F(100+int.from_bytes(hashlib.sha256(raw).digest()[:8],'big')%801,1000)
        else:
            raise ValueError(soc)
        stores.append(Store.make(E,F(row['discharge_mw'])*dt,
                                 eta*F(row['charge_mw'])*dt,E*fraction))
    return tuple(stores)


def proportional(stores):
    """Classical grouping of proportional capacity, ports and initial states."""
    groups=defaultdict(list)
    for i,z in enumerate(stores):
        groups[z.E/z.p,z.q/z.p,z.s/z.p].append(i)
    merged=[];matrix=np.zeros((len(stores),len(groups)))
    for j,(key,indices) in enumerate(sorted(groups.items())):
        weight=sum((stores[i].p for i in indices),F(0))
        E,q,s=key
        merged.append(Store.make(E*weight,weight,q*weight,s*weight))
        for i in indices:
            matrix[i,j]=float(stores[i].p/weight)
    return tuple(merged),matrix


def cell_for_key(key,K):
    """Return row-cover cell in O(1), without enumerating empty lattice sites."""
    A,b=key
    if not (1<=A<=K and 0<=b<=A): raise AssertionError('1<=A<=K and 0<=b<=A')
    if K%2 and A==1:
        return ((1,0),(1,1))
    first=2 if K%2 else 1
    a=A if (A-first)%2==0 else A-1
    whole,remainder=divmod(a+1,3)
    if b<3*whole:
        j,d=divmod(b,3);c=3*j
        triangle_one=(d==0 if A==a else d<2)
        if triangle_one:
            return ((a,c),(a+1,c),(a+1,c+1))
        return ((a,c+1),(a,c+2),(a+1,c+2))
    if remainder==0:
        return ((a+1,a+1),)
    if remainder==1:
        return ((a,a),(a+1,a),(a+1,a+1))
    first_cell=(b==a-1 if A==a else b<=a)
    if first_cell:
        return ((a,a-1),(a+1,a-1),(a+1,a))
    return ((a,a),(a+1,a+1))


def sparse_reassembly(red):
    spectrum=dict(zip(red.keys,red.weights))
    cells=sorted({cell_for_key(k,red.K) for k in red.keys})
    stores=[]
    for cell in cells:
        rho=sum((spectrum.get(k,F(0)) for k in cell),F(0))
        E=sum((a*spectrum.get((a,b),F(0)) for a,b in cell),F(0))
        s=sum((b*spectrum.get((a,b),F(0)) for a,b in cell),F(0))
        stores.append(Store.make(E,red.n*rho,red.m*rho,s))
    pooled=reduce_common_ratio(stores,red.n,red.m)
    if not (pooled.keys==red.keys and pooled.weights==red.weights): raise AssertionError('pooled.keys==red.keys and pooled.weights==red.weights')
    return tuple(stores),pooled


def linear_lift(red):
    index={k:j for j,k in enumerate(red.keys)}
    matrix=np.zeros((len(red.physical),len(red.keys)))
    for c in red.components:
        j=index[c.a,c.b]
        matrix[c.owner,j]+=float(c.weight/red.weights[j])
    return matrix


def floating_decompose(red,states):
    """Numerical evaluation of the proved continuous piecewise-affine map."""
    states=np.asarray(states)
    out=np.zeros((len(red.keys),states.shape[1]))
    index={k:j for j,k in enumerate(red.keys)}
    for c in red.components:
        rho=float(c.rho);lo=float(c.lo);hi=float(c.hi)
        value=states[c.owner]/rho
        k=np.floor(value)
        integral=k*(hi-lo)+np.maximum(0,hi-np.maximum(lo,1-(value-k)))
        out[index[c.a,c.b]]+=rho*integral
    return out


def duration_bucket(value):
    k=value.numerator.bit_length()-value.denominator.bit_length()
    while F(2)**k<value:
        k+=1
    while F(2)**(k-1)>=value:
        k-=1
    return k


@dataclass
class Part:
    owners:tuple
    stores:tuple
    choice:str
    matrix:np.ndarray
    pooled:Reduction|None
    audit:dict

    def lift(self,states):
        canonical=floating_decompose(self.pooled,states) if self.pooled is not None else states
        return self.matrix@canonical


@dataclass
class Compiled:
    original:tuple
    stores:tuple
    parts:tuple
    audit:dict

    def lift(self,states):
        ans=np.zeros((len(self.original),states.shape[1]))
        offset=0
        for p in self.parts:
            count=len(p.stores)
            ans[list(p.owners)]=p.lift(states[offset:offset+count])
            offset+=count
        if not (offset==len(self.stores)): raise AssertionError('offset==len(self.stores)')
        return ans


def compile_fleet(stores,gamma=F(1),side='inner',minutes=60):
    """Transparent frozen clustering; no claim of globally optimal partition."""
    started=time.perf_counter()
    stores=tuple(stores);gamma=F(gamma)
    if not (gamma>=1 and side in ('inner','outer')): raise AssertionError("gamma>=1 and side in ('inner','outer')")
    buckets=defaultdict(list)
    for i,z in enumerate(stores):
        physical_hours=z.E/min(z.p,z.q)*F(minutes,60)
        buckets[duration_bucket(physical_hours)].append(i)
    clusters=[]
    for bucket,indices in sorted(buckets.items()):
        ordered=sorted(indices,key=lambda i:(stores[i].p/stores[i].q,i))
        current=[];rmin=None
        for i in ordered:
            ratio=stores[i].p/stores[i].q
            if current and ratio>rmin*gamma*gamma:
                clusters.append((bucket,tuple(current)))
                current=[]
            if not current:
                rmin=ratio
            current.append(i)
        if current:
            clusters.append((bucket,tuple(current)))
    parts=[];combined=[];worst=F(1)
    for bucket,owners in clusters:
        original=tuple(stores[i] for i in owners)
        ratios=[z.p/z.q for z in original]
        lo=max(ratios)/gamma;hi=gamma*min(ratios)
        R=simplest_fraction(lo,hi);n,m=R.numerator,R.denominator
        modified=[];local_worst=F(1)
        for z,r in zip(original,ratios):
            rho=(min if side=='inner' else max)(z.p/n,z.q/m)
            modified.append(Store.make(z.E,n*rho,m*rho,z.s))
            local_worst=max(local_worst,r/R,R/r)
        if not (local_worst<=gamma): raise AssertionError('local_worst<=gamma')
        modified=tuple(modified)
        red=reduce_common_ratio(modified,n,m)
        pooled_stores,pooled_red=sparse_reassembly(red)
        prop,prop_matrix=proportional(modified)
        candidates=[(len(prop),0,'proportional',prop,prop_matrix,None),
                    (len(red.keys),1,'canonical',red.canonical,linear_lift(red),None),
                    (len(pooled_stores),2,'reassembled',pooled_stores,linear_lift(red),pooled_red)]
        _,_,choice,chosen,matrix,pooled=min(candidates,key=lambda c:c[:2])
        info={'owners':len(owners),'ratio':str(R),'duration_bucket':bucket,
              'K':red.K,'canonical_types':len(red.keys),'pooled_stores':len(pooled_stores),
              'proportional_stores':len(prop),'chosen_stores':len(chosen),'choice':choice,
              'actual_gamma':str(local_worst)}
        parts.append(Part(owners,chosen,choice,matrix,pooled,info))
        combined.extend(chosen);worst=max(worst,local_worst)
    if not (len(combined)<=len(stores)): raise AssertionError('len(combined)<=len(stores)')
    audit={'physical_stores':len(stores),'compiled_stores':len(combined),
           'side':side,'requested_gamma':str(gamma),'actual_gamma':str(worst),
           'lambda':str(1/worst),'mu':str(worst),'clusters':len(parts),
           'canonical_types_before_choice':sum(p.audit['canonical_types'] for p in parts),
           'pooled_stores_before_choice':sum(p.audit['pooled_stores'] for p in parts),
           'construction_seconds':time.perf_counter()-started,
           'parts':[p.audit for p in parts]}
    return Compiled(stores,tuple(combined),tuple(parts),audit)
