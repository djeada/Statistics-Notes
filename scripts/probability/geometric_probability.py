"""Numbers and figures for notes/probability/geometric_probability.md.

python scripts/probability/geometric_probability.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style


def meeting(wait):
    """Two uniform arrivals in one hour, each waiting the given part of the hour."""
    return 1 - (1 - wait) ** 2


def meeting_triangular(wait):
    """The same if both arrival times have the triangular density on [0, 1] with its peak at 1/2.

    Such a time is the mean of two uniform numbers, so the difference of two of them is (S - 2) / 2
    with S the sum of four uniform numbers. The distribution of S is a known polynomial.
    """
    x = 2 - 2 * wait  # P(S < x), needed for 1 <= x <= 2
    return 1 - 2 * (x**4 - 4 * (x - 1) ** 4) / 24


def near_corner(r):
    """P(a uniform point of the unit square is closer than r to a corner)."""
    if r <= 1:
        return np.pi * r**2 / 4
    if r >= np.sqrt(2):
        return 1.0
    return np.sqrt(r**2 - 1) + r**2 / 2 * (np.pi / 2 - 2 * np.arccos(1 / r))


def buffon(needle, gap=1.0):
    """Probability that a needle crosses a line, also for needles longer than the gap."""
    ratio = needle / gap
    if ratio <= 1:
        return 2 * ratio / np.pi
    return 2 / np.pi * (np.arccos(1 / ratio) + ratio * (1 - np.sqrt(1 - 1 / ratio**2)))


def throw_needles(n, seed, needle=1.0):
    """Distance of the center to the nearest line and angle to the lines (gap 1)."""
    rng = np.random.default_rng(seed)
    return rng.uniform(0, 0.5, n), rng.uniform(0, np.pi / 2, n)


CHORDS = {"two random endpoints": 1 / 3, "random point on a radius": 1 / 2, "random midpoint": 1 / 4}


def random_chords(method, n, rng):
    """Distance from the center (radius 1) and direction of n random chords."""
    direction = rng.uniform(0, 2 * np.pi, n)
    if method == "two random endpoints":
        distance = np.cos(rng.uniform(0, np.pi, n) / 2)
    elif method == "random point on a radius":
        distance = rng.uniform(0, 1, n)
    else:
        points = rng.uniform(-1, 1, (2, 3 * n))
        distance = np.hypot(*points)
        distance = distance[distance < 1][:n]
    return distance, direction


def meeting_figure():
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 5.2))
    rng = np.random.default_rng(4)
    band = np.array([[0, 0], [0.25, 0], [1, 0.75], [1, 1], [0.75, 1], [0, 0.25]])
    points = {
        "Any moment equally likely": (rng.uniform(size=(2, 400)), meeting(F(1, 4))),
        "Mostly around 12:30": (rng.triangular(0, 0.5, 1, size=(2, 400)), meeting_triangular(F(1, 4))),
    }
    for ax, (title, (xy, p)) in zip(axes, points.items(), strict=True):
        meet = np.abs(xy[0] - xy[1]) < 0.25
        ax.fill(*band.T, color=C.blue, alpha=0.16, lw=0)
        ax.scatter(*xy[:, meet], s=11, color=C.blue)
        ax.scatter(*xy[:, ~meet], s=11, color="#a8a8a8")
        ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="first friend arrives", ylabel="second friend arrives")
        ax.set_aspect("equal")
        ax.set_title(f"{title}: P = {float(p):.3f}", fontsize=11.5)
        ticks, names = [0, 0.25, 0.5, 0.75, 1], ["12:00", "12:15", "12:30", "12:45", "1:00"]
        ax.set_xticks(ticks, names)
        ax.set_yticks(ticks, names)
        print(f"{title}: {p} = {float(p):.4f}; in the figure {meet.mean():.3f}")
    fig.tight_layout(w_pad=2)
    save(fig, __file__, "meeting")


def corner_figure():
    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.9))
    for ax, r in zip(axes, (0.8, 1.2), strict=True):
        start = np.arccos(1 / r) if r > 1 else 0.0
        arc = np.linspace(start, np.pi / 2 - start, 200)
        ax.fill(np.r_[0, r * np.cos(arc)], np.r_[0, r * np.sin(arc)], color=C.blue, alpha=0.55, lw=0)
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, ec=C.ink, lw=1.6))
        if r > 1:
            side = np.sqrt(r**2 - 1)
            for corners in ([[0, 0], [1, 0], [1, side]], [[0, 0], [0, 1], [side, 1]]):
                ax.fill(*np.array(corners).T, color=C.orange, alpha=0.6, lw=0)
            full = np.linspace(0, np.pi / 2, 200)
            ax.plot(r * np.cos(full), r * np.sin(full), color=C.gray, ls="--", lw=1.1)
            ax.text(0.68, 0.2, "triangle", ha="center", va="center", color=C.ink)
            ax.text(0.2, 0.7, "triangle", ha="center", va="center", color=C.ink, rotation=90)
            ax.text(0.98, 0.42, f"{side:.3f}", ha="right", va="center", color=C.ink, fontsize=10)
            ax.text(0.55, 0.55, "sector", ha="center", va="center", color="white", weight="bold")
        else:
            ax.text(0.34, 0.34, "quarter\ncircle", ha="center", va="center", color="white", weight="bold")
            ax.text(r, -0.02, f"{r}", ha="center", va="top", color=C.gray)
        ax.set(xlim=(-0.03, 1.25), ylim=(-0.08, 1.25))
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(f"r = {r}: area {near_corner(r):.3f}")
    fig.tight_layout()
    save(fig, __file__, "corner")


def floor_needles(n=60):
    """Centers, half extents and hits of n needles of length 1 on lines at a distance of 1."""
    rng = np.random.default_rng(2)
    cx, cy, angle = rng.uniform(0.4, 5.6, n), rng.uniform(0, 4, n), rng.uniform(0, np.pi, n)
    dx, dy = 0.5 * np.cos(angle), 0.5 * np.sin(angle)
    return cx, cy, dx, dy, np.floor(cy - dy) != np.floor(cy + dy)


def buffon_figure():
    fig, (floor, ax) = plt.subplots(1, 2, figsize=(11.2, 4.6), width_ratios=[1.05, 1])
    cx, cy, dx, dy, hit = floor_needles()
    n = len(hit)
    for line in range(5):
        floor.axhline(line, color=C.gray, lw=1.2)
    for i in range(n):
        floor.plot(
            [cx[i] - dx[i], cx[i] + dx[i]],
            [cy[i] - dy[i], cy[i] + dy[i]],
            color=C.orange if hit[i] else "#9a9a9a",
            lw=2,
        )
    print(f"floor: {hit.sum()} of {n} needles cross")
    floor.set(xlim=(-0.2, 6.2), ylim=(-0.65, 4.65), title=f"{hit.sum()} of {n} needles cross a line")
    floor.set_aspect("equal")
    floor.set_axis_off()
    theta = np.linspace(0, np.pi / 2, 200)
    ax.fill_between(theta, 0.5 * np.sin(theta), color=C.orange, alpha=0.45, lw=0)
    ax.plot(theta, 0.5 * np.sin(theta), color=C.orange)
    ax.text(1.03, 0.2, "crosses\narea 1/2", ha="center", va="center", weight="bold")
    ax.text(0.35, 0.38, "misses", ha="center", color=C.gray)
    ax.set(xlim=(0, np.pi / 2), ylim=(0, 0.5), xlabel="angle to the lines", title="All needles: area π/4")
    ax.set_ylabel("distance of the center to the nearest line")
    ax.set_xticks([0, np.pi / 6, np.pi / 3, np.pi / 2], ["0°", "30°", "60°", "90°"])
    ax.set_yticks([0, 0.25, 0.5])
    fig.tight_layout(w_pad=2)
    save(fig, __file__, "buffon")


def bertrand_figure():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    rng = np.random.default_rng(8)
    circle = np.linspace(0, 2 * np.pi, 300)
    for ax, (method, p) in zip(axes, CHORDS.items(), strict=True):
        distance, direction = random_chords(method, 90, rng)
        half = np.sqrt(1 - distance**2)
        for t, a, h in zip(distance, direction, half, strict=True):
            normal, along = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            ends = np.array([t * normal - h * along, t * normal + h * along])
            ax.plot(*ends.T, color=C.orange if t < 0.5 else "#b0b0b0", lw=1)
        ax.plot(np.cos(circle), np.sin(circle), color=C.ink, lw=1.6)
        corners = np.pi / 2 + np.arange(4) * 2 * np.pi / 3
        ax.plot(np.cos(corners), np.sin(corners), color=C.blue, lw=1.8)
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(f"{method}: P = {F(p).limit_denominator(9)}", loc="center", fontsize=11.5)
    fig.tight_layout()
    save(fig, __file__, "bertrand")


def main():
    use_style()
    print("meeting, 15 minutes:", meeting(F(1, 4)), float(meeting(F(1, 4))))
    print("wait for an even chance:", 60 * (1 - np.sqrt(0.5)), "minutes")
    for r in (0.8, 1.0, 1.2, 1.3, 1.5):
        print(f"corner r = {r}: {near_corner(r):.4f}")
    print("Buffon, needle = gap:", buffon(1), "| half as long:", buffon(0.5), "| twice as long:", buffon(2))
    n = 10_000
    distance, angle = throw_needles(n, 3)
    hits = int(np.sum(distance < 0.5 * np.sin(angle)))
    error = np.pi * np.sqrt((1 - buffon(1)) / (buffon(1) * n))
    print(f"{n} simulated needles: {hits} hits, pi is about {2 * n / hits:.4f}, standard error {error:.4f}")
    rng = np.random.default_rng(1)
    for method in CHORDS:
        d = random_chords(method, 10**6, rng)[0]
        print(
            f"{method}: longer than the triangle side {np.mean(d < 0.5):.4f}, than the radius {np.mean(d < 0.75**0.5):.4f}"
        )
    meeting_figure()
    corner_figure()
    buffon_figure()
    bertrand_figure()


if __name__ == "__main__":
    main()
