"""Pack periodic exclusions and select a verified set of schedule offsets."""
from collections.abc import Iterable
from typing import NamedTuple


class Cover(NamedTuple):
    """Selected offsets in greedy order and a bitmap of remaining holes."""

    offsets: tuple[int, ...]
    holes: int


def _int(n: int) -> int:
    if type(n) is not int:
        raise TypeError("expected a Python integer")
    return n


def allowed(start: int, width: int, excluded: Iterable[tuple[int, int]]) -> int:
    """Bit i is set iff start+i avoids every forbidden (residue, period) pair."""
    _int(start)
    if _int(width) < 0:
        raise ValueError("negative width")
    bits = (1 << width) - 1
    for residue, period in excluded:
        if _int(period) < 1:
            raise ValueError("period must be positive")
        j = (_int(residue) - start) % period
        if j >= width:
            continue
        # Trim before shifting: periods may be much larger than the window.
        copies = (width - 1 - j) // period + 1
        if copies == 1:
            pattern = 1
        else:
            pattern = ((1 << (copies * period)) - 1) // ((1 << period) - 1)
        bits &= ~(pattern << j)
    return bits


def _clip(bits: int, offset: int, width: int, mask: int) -> int:
    if offset >= width or offset <= -width:
        return 0
    return ((bits << offset) & mask) if offset >= 0 else bits >> -offset


def _frame(bits: int, width: int) -> int:
    if _int(width) < 0 or _int(bits) < 0 or bits.bit_length() > width:
        raise ValueError("bitmap must fit the nonnegative width")
    return (1 << width) - 1


def uncovered(bits: int, width: int, offsets: Iterable[int]) -> int:
    """Remaining holes for this particular set of shifts, clipped not wrapped."""
    mask = holes = _frame(bits, width)
    for s in offsets:
        holes &= ~_clip(bits, _int(s), width, mask)
    return holes


def choose(bits: int, width: int, offsets: Iterable[int]) -> Cover:
    """Greedily maximize new coverage, breaking ties by the smallest offset.

    Every coverable location is covered, not necessarily with minimum size.
    """
    mask = holes = _frame(bits, width)
    todo = set(map(_int, offsets))
    selected = []
    while holes and todo:
        score, _, shift = max(
            ((_clip(bits, s, width, mask) & holes).bit_count(), -s, s)
            for s in todo
        )
        if not score:
            break
        selected.append(shift)
        holes &= ~_clip(bits, shift, width, mask)
        todo.remove(shift)
    return Cover(tuple(selected), holes)
