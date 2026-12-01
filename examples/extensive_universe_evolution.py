#!/usr/bin/env python3
"""Run a configurable 2-D particle-field universe-evolution toy simulation.

This is an exploratory numerical model, not a validated cosmology or a
relativistic N-body solver. It evolves particles in a periodic box, solves a
smoothed attractive field on a mesh with FFTs, and merges nearby clusters.
The compact defaults are suitable for a GitHub Actions smoke run; increase
--particles and --steps for longer experiments.

Example:
    python examples/extensive_universe_evolution.py \
        --particles 4000 --steps 1200 --grid-size 192 \
        --output-dir outputs/universe-evolution
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree


class PeriodicParticleUniverse:
    """A deterministic 2-D particle-field model in a periodic square box."""

    def __init__(
        self,
        particles: int,
        grid_size: int,
        box_size: float,
        dt: float,
        coupling: float,
        merge_radius: float,
        damping: float,
        seed: int,
    ) -> None:
        self.grid_size = grid_size
        self.box_size = box_size
        self.dx = box_size / grid_size
        self.dt = dt
        self.coupling = coupling
        self.merge_radius = merge_radius
        self.damping = damping

        rng = np.random.default_rng(seed)
        self.position = rng.uniform(0.0, box_size, size=(particles, 2))
        self.velocity = rng.normal(0.0, 0.15, size=(particles, 2))
        self.mass = np.ones(particles, dtype=np.float64)

        k = 2.0 * np.pi * np.fft.fftfreq(grid_size, d=self.dx)
        kx, ky = np.meshgrid(k, k, indexing="ij")
        k2 = kx * kx + ky * ky
        softening_k = 2.0 * np.pi / (0.15 * box_size)
        green = -1.0 / (k2 + softening_k * softening_k)
        green[0, 0] = 0.0  # remove the unobservable periodic-box mean mode
        self.kx = kx
        self.ky = ky
        self.green = green

    def _deposit_source(self) -> np.ndarray:
        """Deposit cluster weights on the mesh with bilinear assignment."""
        source = np.zeros((self.grid_size, self.grid_size), dtype=np.float64)
        grid_x = self.position[:, 0] / self.dx
        grid_y = self.position[:, 1] / self.dx
        base_x = np.floor(grid_x).astype(np.int64)
        base_y = np.floor(grid_y).astype(np.int64)
        frac_x = grid_x - base_x
        frac_y = grid_y - base_y
        x0 = base_x % self.grid_size
        y0 = base_y % self.grid_size
        x1 = (x0 + 1) % self.grid_size
        y1 = (y0 + 1) % self.grid_size
        weight = self.mass ** (2.0 / 3.0)

        np.add.at(source, (x0, y0), weight * (1.0 - frac_x) * (1.0 - frac_y))
        np.add.at(source, (x1, y0), weight * frac_x * (1.0 - frac_y))
        np.add.at(source, (x0, y1), weight * (1.0 - frac_x) * frac_y)
        np.add.at(source, (x1, y1), weight * frac_x * frac_y)
        return source

    def _interpolate(self, field: np.ndarray) -> np.ndarray:
        """Bilinearly interpolate a mesh field at particle positions."""
        gx = self.position[:, 0] / self.dx
        gy = self.position[:, 1] / self.dx
        bx = np.floor(gx).astype(np.int64)
        by = np.floor(gy).astype(np.int64)
        fx = gx - bx
        fy = gy - by
        x0 = bx % self.grid_size
        y0 = by % self.grid_size
        x1 = (x0 + 1) % self.grid_size
        y1 = (y0 + 1) % self.grid_size
        return (
            field[x0, y0] * (1.0 - fx) * (1.0 - fy)
            + field[x1, y0] * fx * (1.0 - fy)
            + field[x0, y1] * (1.0 - fx) * fy
            + field[x1, y1] * fx * fy
        )

    def _acceleration(self) -> np.ndarray:
        source_k = np.fft.fft2(self._deposit_source())
        potential_k = source_k * self.green
        grad_x = np.fft.ifft2(1j * self.kx * potential_k).real
        grad_y = np.fft.ifft2(1j * self.ky * potential_k).real
        return -self.coupling * np.column_stack(
            (self._interpolate(grad_x), self._interpolate(grad_y))
        )

    @staticmethod
    def _find(parent: np.ndarray, item: int) -> int:
        root = item
        while parent[root] != root:
            parent[root] = parent[parent[root]]
            root = int(parent[root])
        while parent[item] != item:
            next_item = int(parent[item])
            parent[item] = root
            item = next_item
        return root

    def _merge_neighbors(self) -> int:
        """Merge connected close-particle groups using a periodic KD-tree."""
        count = len(self.mass)
        if count < 2:
            return 0

        tree = cKDTree(self.position, boxsize=self.box_size)
        pairs = tree.query_pairs(self.merge_radius, output_type="ndarray")
        if pairs.size == 0:
            return 0

        parent = np.arange(count, dtype=np.int64)
        for left, right in pairs:
            root_left = self._find(parent, int(left))
            root_right = self._find(parent, int(right))
            if root_left != root_right:
                parent[root_right] = root_left

        roots = np.fromiter(
            (self._find(parent, i) for i in range(count)),
            dtype=np.int64,
            count=count,
        )
        _, group = np.unique(roots, return_inverse=True)
        groups = int(group.max()) + 1
        if groups == count:
            return 0

        old_mass = self.mass
        new_mass = np.bincount(group, weights=old_mass, minlength=groups)
        angles = self.position * (2.0 * np.pi / self.box_size)
        new_position = np.empty((groups, 2), dtype=np.float64)
        for axis in range(2):
            sin_sum = np.bincount(
                group, weights=old_mass * np.sin(angles[:, axis]), minlength=groups
            )
            cos_sum = np.bincount(
                group, weights=old_mass * np.cos(angles[:, axis]), minlength=groups
            )
            mean_angle = np.mod(np.arctan2(sin_sum, cos_sum), 2.0 * np.pi)
            new_position[:, axis] = mean_angle * self.box_size / (2.0 * np.pi)

        new_velocity = np.column_stack(
            [
                np.bincount(
                    group,
                    weights=old_mass * self.velocity[:, axis],
                    minlength=groups,
                ) / new_mass
                for axis in range(2)
            ]
        )

        merged_count = count - groups
        self.position = new_position
        self.velocity = new_velocity
        self.mass = new_mass
        return merged_count

    def step(self) -> int:
        """Advance one semi-implicit Euler step and merge close clusters."""
        acceleration = self._acceleration()
        self.velocity = (self.velocity + self.dt * acceleration) * self.damping
        self.position = (self.position + self.dt * self.velocity) % self.box_size
        return self._merge_neighbors()

    def snapshot(self, step: int) -> dict[str, float | int]:
        speed2 = np.sum(self.velocity * self.velocity, axis=1)
        return {
            "step": step,
            "time": step * self.dt,
            "clusters": len(self.mass),
            "largest_cluster_mass": float(np.max(self.mass)),
            "total_mass": float(np.sum(self.mass)),
            "kinetic_proxy": float(0.5 * np.sum(self.mass * speed2)),
            "mean_speed": float(np.mean(np.sqrt(speed2))),
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--particles", type=int, default=1500, help="initial particles")
    parser.add_argument("--steps", type=int, default=500, help="number of time steps")
    parser.add_argument("--grid-size", type=int, default=128, help="FFT mesh cells per side")
    parser.add_argument("--box-size", type=float, default=100.0, help="periodic box width")
    parser.add_argument("--dt", type=float, default=0.25, help="time step")
    parser.add_argument("--coupling", type=float, default=4.5, help="field acceleration scale")
    parser.add_argument("--merge-radius", type=float, default=1.2, help="merge radius")
    parser.add_argument("--damping", type=float, default=0.992, help="velocity retention per step")
    parser.add_argument("--seed", type=int, default=7, help="random seed")
    parser.add_argument("--save-every", type=int, default=10, help="history sampling interval")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs") / "universe-evolution",
        help="directory for CSV, JSON, and PNG output",
    )
    args = parser.parse_args()

    if args.particles < 1 or args.steps < 1 or args.grid_size < 16:
        parser.error("particles and steps must be positive; grid-size must be at least 16")
    if args.box_size <= 0 or args.dt <= 0 or args.coupling < 0:
        parser.error("box-size and dt must be positive; coupling cannot be negative")
    if args.merge_radius <= 0 or args.merge_radius >= args.box_size / 2:
        parser.error("merge-radius must be positive and less than half the box-size")
    if not 0.0 <= args.damping <= 1.0:
        parser.error("damping must be between 0 and 1")
    if args.save_every < 1:
        parser.error("save-every must be at least 1")
    return args


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    simulation = PeriodicParticleUniverse(
        particles=args.particles,
        grid_size=args.grid_size,
        box_size=args.box_size,
        dt=args.dt,
        coupling=args.coupling,
        merge_radius=args.merge_radius,
        damping=args.damping,
        seed=args.seed,
    )

    history = [simulation.snapshot(0)]
    total_merged = 0
    start = time.perf_counter()
    for step in range(1, args.steps + 1):
        total_merged += simulation.step()
        if step % args.save_every == 0 or step == args.steps:
            history.append(simulation.snapshot(step))
            print(
                f"step {step:>6}/{args.steps}: "
                f"clusters={len(simulation.mass):>6}, "
                f"largest={np.max(simulation.mass):.0f}",
                flush=True,
            )
    elapsed = time.perf_counter() - start

    csv_path = args.output_dir / "history.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)

    summary = {
        "model": "2-D periodic particle-field toy simulation",
        "scientific_status": "exploratory model; not a validated cosmology or relativistic solver",
        "parameters": {
            "initial_particles": args.particles,
            "steps": args.steps,
            "grid_size": args.grid_size,
            "box_size": args.box_size,
            "dt": args.dt,
            "coupling": args.coupling,
            "merge_radius": args.merge_radius,
            "damping": args.damping,
            "seed": args.seed,
            "save_every": args.save_every,
        },
        "final_clusters": int(len(simulation.mass)),
        "largest_cluster_mass": float(np.max(simulation.mass)),
        "total_mass": float(np.sum(simulation.mass)),
        "particles_merged": int(total_merged),
        "runtime_seconds": elapsed,
        "history_csv": csv_path.name,
    }
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    steps = np.array([row["step"] for row in history])
    clusters = np.array([row["clusters"] for row in history])
    largest = np.array([row["largest_cluster_mass"] for row in history])
    kinetic = np.array([row["kinetic_proxy"] for row in history])
    density, _, _ = np.histogram2d(
        simulation.position[:, 0],
        simulation.position[:, 1],
        bins=args.grid_size,
        range=[[0.0, args.box_size], [0.0, args.box_size]],
        weights=simulation.mass,
    )

    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    axes[0, 0].plot(steps, clusters, color="#2563eb")
    axes[0, 0].set(title="Cluster count", xlabel="Step", ylabel="Clusters")
    axes[0, 1].plot(steps, largest, color="#dc2626")
    axes[0, 1].set(title="Largest cluster", xlabel="Step", ylabel="Mass")
    axes[1, 0].plot(steps, kinetic, color="#059669")
    axes[1, 0].set(title="Kinetic proxy", xlabel="Step", ylabel="Model units")
    image = axes[1, 1].imshow(
        density.T,
        origin="lower",
        extent=(0.0, args.box_size, 0.0, args.box_size),
        cmap="magma",
        interpolation="nearest",
    )
    axes[1, 1].set(title="Final mass density", xlabel="x", ylabel="y")
    fig.colorbar(image, ax=axes[1, 1], label="Cluster mass")
    fig.suptitle("Periodic 2-D universe evolution (toy model)")
    plot_path = args.output_dir / "evolution.png"
    fig.savefig(plot_path, dpi=150)
    plt.close(fig)

    print(json.dumps(summary, indent=2))
    print(f"Saved: {csv_path}, {summary_path}, {plot_path}")


if __name__ == "__main__":
    main()
