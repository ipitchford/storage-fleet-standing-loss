"""Exact finite-port storage reduction, using rational arithmetic.

One decision interval is the unit of time.  p and q are maximum usable-energy
decrements and increments per interval.  The theorem requires p:q=n:m for
every store, with positive integers n,m.  Conversion losses are not included
here: common-efficiency use additionally requires a common direction of flow.

The reduction preserves aggregate trajectories and supports causal policy
implementation.  It is not an algorithm that causally disaggregates every
offline-feasible sequence of aggregate requests.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Sequence


def F(x) -> Fraction:
    """Read decimal strings, integers and Fractions without binary rounding."""
    if isinstance(x, float):
        raise TypeError("Use decimal strings or Fraction, not binary floats")
    return Fraction(x)


def floor(x: Fraction) -> int:
    return x.numerator // x.denominator


def ceil(x: Fraction) -> int:
    return -((-x.numerator) // x.denominator)


@dataclass(frozen=True)
class Store:
    E: Fraction
    p: Fraction
    q: Fraction
    s: Fraction

    @classmethod
    def make(cls, E, p, q, s):
        v = cls(*(F(z) for z in (E, p, q, s)))
        if v.E <= 0 or v.p <= 0 or v.q <= 0:
            raise ValueError("Capacity and both rates must be positive")
        if not 0 <= v.s <= v.E:
            raise ValueError("Initial state must lie within capacity")
        return v


@dataclass(frozen=True)
class Component:
    owner: int
    a: int
    b: int
    weight: Fraction
    lo: Fraction
    hi: Fraction
    rho: Fraction


def floor_integral(v: Fraction, lo: Fraction, hi: Fraction) -> Fraction:
    """Integral of floor(v+u) over 0<=lo<=hi<=1, exactly."""
    k = floor(v)
    threshold = 1 - (v - k)
    return k * (hi - lo) + max(F(0), hi - max(lo, threshold))


@dataclass
class Reduction:
    physical: tuple[Store, ...]
    n: int
    m: int
    keys: tuple[tuple[int, int], ...]
    weights: tuple[Fraction, ...]
    components: tuple[Component, ...]

    @property
    def canonical(self) -> tuple[Store, ...]:
        return tuple(Store(a*w, self.n*w, self.m*w, b*w)
                     for (a, b), w in zip(self.keys, self.weights))

    @property
    def K(self) -> int:
        return max(ceil(z.E / (z.p / self.n)) for z in self.physical)

    @property
    def type_bound(self) -> int:
        return self.K * (self.K + 3) // 2

    def decompose_state(self, states: Sequence[Fraction]) -> tuple[Fraction, ...]:
        """Causal physical-to-canonical state map using the fixed partition.

        Apply separately at each time.  Consecutive feasible physical states
        map to consecutive feasible canonical states; no future is accessed.
        """
        if len(states) != len(self.physical):
            raise ValueError("Wrong number of physical states")
        states = tuple(F(z) for z in states)
        if any(not 0 <= x <= z.E for x, z in zip(states, self.physical)):
            raise ValueError("Physical state outside capacity")
        totals = defaultdict(Fraction)
        for c in self.components:
            totals[c.a, c.b] += c.rho * floor_integral(
                states[c.owner] / c.rho, c.lo, c.hi)
        return tuple(totals[key] for key in self.keys)

    def lift_state(self, states: Sequence[Fraction]) -> tuple[Fraction, ...]:
        """Causal implementation map from canonical to physical states.

        Split a type's state in fixed proportions among its constituent
        components, then sum the components owned by each physical store.
        Controller implementations can maintain the canonical state internally.
        """
        if len(states) != len(self.keys):
            raise ValueError("Wrong number of canonical states")
        states = tuple(F(z) for z in states)
        if any(not 0 <= x <= z.E for x, z in zip(states, self.canonical)):
            raise ValueError("Canonical state outside capacity")
        per_weight = {key: x / w for key, w, x in
                      zip(self.keys, self.weights, states)}
        result = [F(0) for _ in self.physical]
        for c in self.components:
            result[c.owner] += c.weight * per_weight[c.a, c.b]
        return tuple(result)

    def audit(self) -> dict:
        stocks = self.decompose_state(tuple(z.s for z in self.physical))
        if not (stocks == tuple(z.s for z in self.canonical)): raise AssertionError('stocks == tuple(z.s for z in self.canonical)')
        if not (self.lift_state(stocks) == tuple(z.s for z in self.physical)): raise AssertionError('self.lift_state(stocks) == tuple(z.s for z in self.physical)')
        if not (sum(z.E for z in self.physical) == sum(z.E for z in self.canonical)): raise AssertionError('sum(z.E for z in self.physical) == sum(z.E for z in self.canonical)')
        if not (sum(z.s for z in self.physical) == sum(z.s for z in self.canonical)): raise AssertionError('sum(z.s for z in self.physical) == sum(z.s for z in self.canonical)')
        if not (len(self.canonical) <= self.type_bound): raise AssertionError('len(self.canonical) <= self.type_bound')
        for i, z in enumerate(self.physical):
            cs = [c for c in self.components if c.owner == i]
            if not (sum(c.a*c.weight for c in cs) == z.E): raise AssertionError('sum(c.a*c.weight for c in cs) == z.E')
            if not (sum(c.b*c.weight for c in cs) == z.s): raise AssertionError('sum(c.b*c.weight for c in cs) == z.s')
            # Deleted zero-capacity components carry unusable rate only.
            if not (self.n*sum(c.weight for c in cs) <= z.p): raise AssertionError('self.n*sum(c.weight for c in cs) <= z.p')
            if not (self.m*sum(c.weight for c in cs) <= z.q): raise AssertionError('self.m*sum(c.weight for c in cs) <= z.q')
            if not (len(cs) <= 3): raise AssertionError('len(cs) <= 3')
        return {"physical_stores": len(self.physical),
                "canonical_stores": len(self.keys), "K": self.K,
                "type_bound": self.type_bound,
                "components": len(self.components),
                "energy_capacity": str(sum(z.E for z in self.physical)),
                "initial_energy": str(sum(z.s for z in self.physical))}


def reduce_common_ratio(stores: Iterable[Store], n: int = 1, m: int = 1) -> Reduction:
    if not isinstance(n, int) or not isinstance(m, int) or n <= 0 or m <= 0:
        raise ValueError("n and m must be positive integers")
    stores = tuple(stores)
    if not stores:
        raise ValueError("An empty fleet is not supported")
    components = []
    weights = defaultdict(Fraction)
    for i, z in enumerate(stores):
        rho = z.p / n
        if z.q != m*rho:
            raise ValueError("All stores must have the specified p:q ratio")
        e, s = z.E/rho, z.s/rho
        breaks = sorted({F(0), F(1), 1-(e-floor(e)), 1-(s-floor(s))})
        for lo, hi in zip(breaks, breaks[1:]):
            if hi == lo:
                continue
            u = (lo+hi)/2
            a, b = floor(e+u), floor(s+u)
            if a == 0:
                if not (b == 0): raise AssertionError('b == 0')
                continue
            if not (0 <= b <= a): raise AssertionError('0 <= b <= a')
            c = Component(i, a, b, rho*(hi-lo), lo, hi, rho)
            components.append(c)
            weights[a, b] += c.weight
    keys = tuple(sorted(weights))
    return Reduction(stores, n, m, keys, tuple(weights[k] for k in keys),
                     tuple(components))


def feasible_step(previous, current, stores) -> bool:
    return all(0 <= y <= z.E and -z.p <= y-x <= z.q
               for x, y, z in zip(previous, current, stores))


if __name__ == "__main__":
    import json
    red = reduce_common_ratio([Store.make("1.5", 1, 1, ".75")])
    print(json.dumps({**red.audit(),
                      "canonical": [{k: str(getattr(z, k))
                                     for k in ("E", "p", "q", "s")}
                                    for z in red.canonical]}, indent=2))
