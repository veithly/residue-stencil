# Residue Stencil

Pack recurring schedule exclusions into an integer bitmap, then choose a
small deterministic set of offsets that covers all reachable slots. Python
3.10+, standard library only.

For example, a rotating crew is unavailable on days congruent to 1 modulo 3.
A second crew can take the same finite schedule with a one-day offset in either direction:

```pycon
>>> from residue_stencil import allowed, choose, uncovered
>>> bits = allowed(0, 9, [(1, 3)])
>>> [day for day in range(9) if bits >> day & 1]
[0, 2, 3, 5, 6, 8]
>>> answer = choose(bits, 9, [-1, 0, 1])
>>> answer
Cover(offsets=(0, -1), holes=0)
>>> uncovered(bits, 9, [0, 1])
0

```

- `allowed(start, width, excluded)` sets bit *i* when the integer
  *start+i* is outside every excluded residue class. Rules are
  `(residue, positive_period)`; residues and the origin can be negative.
  A geometric sum constructs each periodic mask, without iterating its hits
  or expanding a common period.
- `choose(bits, width, offsets)` repeatedly takes the shift gaining the most
  remaining slots. Smaller signed offsets win ties. A positive offset moves
  a set bit to a higher index. Shifts clip to the original window, **not**
  wrap around. The resulting set covers all reachable slots but may not be
  the smallest possible. Set bits in `holes` are exactly unreachable slots.
- `uncovered(bits, width, offsets)` verifies a proposed selection independently
  of the greedy order. Inputs must be Python integers; width is nonnegative
  and bits must fit that width. The empty window has no holes.

Choose a practical window size: each dense mask occupies roughly width/8 bytes,
with temporary big integers for arithmetic. Use trusted input sizes. With
*m* distinct offsets and *r* selected, the greedy step takes at most
*m(r+1)* mask comparisons and keeps only a constant number of full masks
plus the offsets. No shift table is stored.

Run `python -B -m unittest -v` and `python -B -m doctest README.md`. Tests
include 16,065 single-rule cases and 1,000 seeded comparisons with an
independent set-based optimizer. MIT licensed.
