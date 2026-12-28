"""First-principles design checks. SI units unless a name says otherwise."""

from __future__ import annotations

import math

G = 9.80665
C_LIGHT = 299_792_458.0
RHO_WATER = 1000.0
RHO_AIR = 1.225


def _positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def traction_limit(mu: float, normal_force: float) -> float:
    """Largest drawbar pull, mu * N, in newtons."""
    if mu < 0 or normal_force < 0:
        raise ValueError("mu and normal force must be non-negative")
    return mu * normal_force


def traction_demand(mass: float, slope_deg: float = 0.0, tether_drag: float = 0.0, process_force: float = 0.0) -> float:
    """Force the drive must supply along the path, in newtons."""
    return mass * G * math.sin(math.radians(slope_deg)) + tether_drag + process_force


def traction_margin(mu: float, normal_force: float, demand: float) -> float:
    """Available pull divided by demand. Above 1 the vehicle can move."""
    if demand <= 0:
        return math.inf
    return traction_limit(mu, normal_force) / demand


def wall_press_force(mass: float, mu: float, tether_drag: float = 0.0, safety: float = 1.5, arms: int = 3) -> float:
    """Normal force per arm needed to hold a robot in a vertical pipe."""
    _positive("mu", mu)
    _positive("arms", arms)
    total = safety * (mass * G + tether_drag) / mu
    return total / arms


def magnet_hold_required(mass: float, drag: float = 0.0, safety: float = 2.0, buoyancy: float = 0.0) -> float:
    """Holding force for an overhead magnetic crawler, in newtons."""
    return safety * (max(mass * G - buoyancy, 0.0) + drag)


def magnet_shear_required(mass: float, mu: float, drag: float = 0.0, safety: float = 2.0) -> float:
    """Normal force needed so a magnetic crawler does not slide down a vertical wall."""
    _positive("mu", mu)
    return safety * (mass * G + drag) / mu


def suction_force(delta_p: float, diameter: float, cups: int = 1, efficiency: float = 1.0) -> float:
    """Holding force of vacuum cups, delta_p * area, in newtons."""
    _positive("diameter", diameter)
    area = math.pi * diameter**2 / 4.0
    return delta_p * area * cups * efficiency


def capstan_ratio(mu: float, wrap_rad: float) -> float:
    """T_out / T_in around bends."""
    if mu < 0 or wrap_rad < 0:
        raise ValueError("mu and wrap angle must be non-negative")
    return math.exp(mu * wrap_rad)


def tether_tension(base_tension: float, mu: float, bends: int, bend_deg: float = 90.0) -> float:
    """Tension at the robot after a run of bends."""
    return base_tension * capstan_ratio(mu, bends * math.radians(bend_deg))


def max_bends(base_tension: float, mu: float, limit: float, bend_deg: float = 90.0) -> int:
    """Number of bends a tether can pass before tension exceeds the limit."""
    _positive("base_tension", base_tension)
    if limit <= base_tension:
        return 0
    if mu == 0:
        return 10**6
    per_bend = mu * math.radians(bend_deg)
    return int(math.floor(math.log(limit / base_tension) / per_bend + 1e-12))


def tether_stretch(length: float, tension: float, stiffness: float) -> float:
    """Elastic stretch of a tether. stiffness is EA in newtons."""
    _positive("stiffness", stiffness)
    return length * tension / stiffness


def retrieval_margin(break_strength: float, dead_pull: float) -> float:
    _positive("dead_pull", dead_pull)
    return break_strength / dead_pull


def te11_cutoff(diameter: float) -> float:
    """TE11 cutoff frequency of a circular metal pipe, in hertz."""
    _positive("diameter", diameter)
    return 1.841 * C_LIGHT / (math.pi * diameter)


def drag_force(speed: float, area: float, cd: float = 1.0, rho: float = RHO_WATER) -> float:
    return 0.5 * rho * cd * area * speed**2


def buoyancy_force(volume: float, rho: float = RHO_WATER) -> float:
    return rho * G * volume


def foam_volume(mass: float, displaced: float, foam_density: float = 200.0, rho: float = RHO_WATER) -> float:
    """Extra foam volume that brings a vehicle to neutral buoyancy."""
    if foam_density >= rho:
        raise ValueError("foam must be lighter than the fluid")
    deficit = mass - rho * displaced
    return max(deficit, 0.0) / (rho - foam_density)


def hydrostatic_pressure(depth: float, rho: float = RHO_WATER) -> float:
    return rho * G * depth


def hoop_stress(pressure: float, diameter: float, wall: float) -> float:
    """Thin-wall hoop stress."""
    _positive("wall", wall)
    return pressure * diameter / (2.0 * wall)


def wheel_torque(force: float, radius: float, driven_wheels: int = 2) -> float:
    _positive("driven_wheels", driven_wheels)
    return force * radius / driven_wheels


def drive_power(force: float, speed: float, efficiency: float = 0.6) -> float:
    _positive("efficiency", efficiency)
    return force * speed / efficiency


def endurance_hours(energy_wh: float, power_w: float, usable: float = 0.8) -> float:
    _positive("power_w", power_w)
    return energy_wh * usable / power_w


def hover_power(mass: float, rotor_diameter: float, rotors: int = 4, figure_of_merit: float = 0.6) -> float:
    """Momentum-theory hover power in watts."""
    _positive("rotor_diameter", rotor_diameter)
    area = rotors * math.pi * rotor_diameter**2 / 4.0
    thrust = mass * G
    return thrust**1.5 / math.sqrt(2.0 * RHO_AIR * area) / figure_of_merit


def ground_sample_distance(range_m: float, fov_deg: float, pixels: int) -> float:
    """Metres per pixel on a flat target facing the camera."""
    _positive("pixels", pixels)
    width = 2.0 * range_m * math.tan(math.radians(fov_deg) / 2.0)
    return width / pixels


def crack_width(pixels: float, gsd: float) -> float:
    return pixels * gsd


def ut_thickness(time_of_flight: float, velocity: float = 5900.0) -> float:
    """Pulse-echo thickness. time_of_flight is the round trip in seconds."""
    return velocity * time_of_flight / 2.0


def bend_force(length: float, thickness: float, die_opening: float, uts: float = 310e6) -> float:
    """Air-bend force estimate for a press brake, in newtons."""
    _positive("die_opening", die_opening)
    return 1.42 * uts * length * thickness**2 / die_opening


def fits_opening(width: float, height: float, opening: float, clearance: float = 0.0) -> bool:
    """True if a rectangular section passes a round opening."""
    return math.hypot(width, height) + clearance <= opening


def elbow_max_length(bore: float, body: float, bend_radius: float) -> float:
    """Longest rigid cylinder that passes a bend, from the chord geometry."""
    if body >= bore:
        return 0.0
    outer = bend_radius + bore / 2.0
    inner = bend_radius - bore / 2.0 + body
    if inner >= outer:
        return 0.0
    return 2.0 * math.sqrt(outer**2 - inner**2)
