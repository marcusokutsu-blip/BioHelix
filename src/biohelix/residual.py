"""One predicate. Scale, background, and amplify move the numbers. They do not move the rule."""

from __future__ import annotations

from .constants import KAPPA_BASE, PHI_SCALE, R_CAP, Z_CAP
from .errors import CharterFail, ScaleError


def finite(name: str, value: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CharterFail(f"{name} is not a number") from exc
    if number != number or number in (float("inf"), float("-inf")):
        raise CharterFail(f"{name} is not finite")
    return number


def clamp_unit(value: float) -> float:
    number = finite("unit", value)
    if number < 0.0:
        return 0.0
    if number > 1.0:
        return 1.0
    return number


def contain_z(background_z: float) -> float:
    """Host score in SD. Contained to ±Z_CAP so a runaway score cannot erase the floor."""
    z = finite("background_z", background_z)
    if z > Z_CAP:
        return Z_CAP
    if z < -Z_CAP:
        return -Z_CAP
    return z


def contain_r(residual: float) -> float:
    r = finite("R", residual)
    if r < 0.0:
        return 0.0
    if r > R_CAP:
        return R_CAP
    return r


def kappa_at(scale: str, background_z: float = 0.0) -> float:
    """Φ_scale reseats the floor. Aligned background (z>0) lowers it. Opposing raises it.

    factor = 2^(-z). z=+1 halves. z=-1 doubles. z is contained.
    """
    if scale not in PHI_SCALE:
        raise ScaleError(f"unknown scale: {scale}")
    z = contain_z(background_z)
    return KAPPA_BASE * PHI_SCALE[scale] * (2.0 ** (-z))


def clears(recovered: float, kappa: float) -> bool:
    """Strict. A residual equal to the floor stays booked."""
    return finite("recovered", recovered) > finite("kappa", kappa)


def resz_pack(leftover: float, stage: float) -> tuple[bool, float]:
    """Keep the stage only when the packed remainder is strictly smaller.

    Packed size is |leftover − stage| after rounding to 1e-10, so a 1-ulp
    float wobble is not a decrease and is not an increase. A stage equal to
    the leftover packs to zero and is kept. A stage of zero does not shrink.
    A stage whose remainder is at least as large as the leftover is discarded.
    """
    before = round(finite("leftover", leftover), 10)
    step = round(finite("stage", stage), 10)
    packed = round(abs(before - step), 10)
    if before > 0.0 and packed < before:
        return True, packed
    return False, before
