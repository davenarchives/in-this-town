"""Camera motion & shot cadence helpers for Blender 5.3 (v2).

Implements the pacing and camera language derived from `OtbLL6OBNE4` and the
30fps FFT phase-correlation / 60-frame analysis of `ref-1..5`:
- Viral shot lengths: 36-48 frames (1.2s-1.6s at 30fps)
- Smooth slow-in/slow-out camera glides: 16-23 frames (cubic ease-in-out,
  zero abrupt 3-frame snaps)
- Continuous gentle push-in / lateral parallax drift on ~70% of shots
- Automatic Vector look-at aim tracking with optional Dutch tilt (`roll_deg`)
- Optional per-shot shallow depth of field (`fstop`) on medium/close-up shots
- Pure `keyframe_insert` baking for 100% reliability with Blender 5.3 layered
  actions (no legacy `action.fcurves` calls).
"""

import math
from mathutils import Quaternion, Vector

# Viral cadence & motion constants (30fps)
FPS = 30
SHOT_FRAMES_MIN = 36   # 1.2s
SHOT_FRAMES_MAX = 48   # 1.6s
GLIDE_FRAMES_MIN = 16  # ~0.53s smooth cubic glide
GLIDE_FRAMES_MAX = 23  # ~0.77s smooth cubic glide
DEFAULT_LENS = 35.0


def _clamp01(t):
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return float(t)


def ease_io(t):
    """Cubic slow-in / slow-out easing for smooth 16-23 frame camera glides."""
    t = _clamp01(t)
    if t < 0.5:
        return 4.0 * t * t * t
    u = -2.0 * t + 2.0
    return 1.0 - (u * u * u) * 0.5


def ease_out(t):
    """Cubic ease-out (fast start, gentle settle)."""
    t = _clamp01(t)
    u = 1.0 - t
    return 1.0 - (u * u * u)


def lerp_vec(a, b, t):
    """Linearly interpolate between two 3D vectors/tuples at factor `t`."""
    va = Vector(a)
    vb = Vector(b)
    return va.lerp(vb, float(t))


def _resolve_easing(easing):
    if callable(easing):
        return easing
    if easing == "io":
        return ease_io
    if easing == "out":
        return ease_out
    if easing == "linear":
        return _clamp01
    if easing == "in":
        return lambda t: _clamp01(t) ** 3
    raise ValueError(
        f"Unsupported easing {easing!r}; expected 'io', 'linear', 'out', 'in', or callable."
    )


def _aim_cam_internal(cam_obj, loc, target, lens=DEFAULT_LENS, roll_deg=0.0, fstop=None, prev_euler=None):
    v_loc = Vector(loc)
    v_tgt = Vector(target)
    direction = v_tgt - v_loc
    dist = direction.length

    cam_obj.location = v_loc

    if dist < 1e-6:
        rot_quat = Vector((0.0, 1.0, 0.0)).to_track_quat("-Z", "Y")
    else:
        rot_quat = direction.to_track_quat("-Z", "Y")

    if roll_deg:
        roll_quat = Quaternion((0.0, 0.0, 1.0), math.radians(float(roll_deg)))
        rot_quat = rot_quat @ roll_quat

    if cam_obj.rotation_mode != "XYZ":
        cam_obj.rotation_mode = "XYZ"

    if prev_euler is not None:
        cam_obj.rotation_euler = rot_quat.to_euler("XYZ", prev_euler)
    else:
        cam_obj.rotation_euler = rot_quat.to_euler("XYZ")

    cam_data = cam_obj.data
    cam_data.lens = float(lens)

    focus_dist = max(0.05, dist)
    dof = cam_data.dof
    dof.focus_distance = focus_dist
    if fstop is not None:
        dof.use_dof = True
        dof.aperture_fstop = float(fstop)
    else:
        dof.use_dof = False

    return cam_obj


def aim_cam(cam_obj, loc, target, lens=DEFAULT_LENS, roll_deg=0.0, fstop=None):
    """Position `cam_obj` at `loc`, aim `-Z` at `target` (+Y up + optional Dutch tilt),
    set `lens`, and configure or disable depth of field.
    """
    return _aim_cam_internal(
        cam_obj,
        loc=loc,
        target=target,
        lens=lens,
        roll_deg=roll_deg,
        fstop=fstop,
        prev_euler=None,
    )


def bake_shot(
    cam_obj,
    f_start,
    f_end,
    loc0,
    loc1,
    tgt0,
    tgt1,
    lens0=DEFAULT_LENS,
    lens1=None,
    roll_deg=0.0,
    fstop=None,
    easing="io",
):
    """Bake a camera shot frame-by-frame across `range(f_start, f_end + 1)`.

    Keyframes `location`, `rotation_euler`, `data.lens`, and `data.dof`
    (`use_dof`, `focus_distance`, and `aperture_fstop` when `fstop` is set)
    using standard `keyframe_insert` for full Blender 5.3 layered-action
    compatibility.

    Args:
        cam_obj: Blender Camera Object.
        f_start: Inclusive start frame.
        f_end: Inclusive end frame.
        loc0, loc1: Start and end camera world positions (Vector or 3-tuple).
        tgt0, tgt1: Start and end look-at targets (Vector or 3-tuple).
        lens0: Start focal length in mm (default 35.0).
        lens1: End focal length in mm (defaults to `lens0`).
        roll_deg: Dutch tilt in degrees (float or `(roll0, roll1)` tuple).
        fstop: Aperture f-stop for shallow DOF, or `None` to disable DOF.
        easing: `'io'` (cubic glide), `'linear'` (steady push-in/drift),
            `'out'`, `'in'`, or a custom callable `f(t) -> float`.
    """
    f_start = int(f_start)
    f_end = int(f_end)
    if lens1 is None:
        lens1 = lens0

    if isinstance(roll_deg, (tuple, list)):
        roll0, roll1 = float(roll_deg[0]), float(roll_deg[1])
    else:
        roll0 = roll1 = float(roll_deg)

    ease_fn = _resolve_easing(easing)
    span = float(f_end - f_start)
    prev_euler = None

    for frame in range(f_start, f_end + 1):
        raw_t = 0.0 if span <= 0.0 else (frame - f_start) / span
        t = ease_fn(raw_t)

        loc = lerp_vec(loc0, loc1, t)
        tgt = lerp_vec(tgt0, tgt1, t)
        lens = float(lens0) + (float(lens1) - float(lens0)) * t
        roll = roll0 + (roll1 - roll0) * t

        _aim_cam_internal(
            cam_obj,
            loc=loc,
            target=tgt,
            lens=lens,
            roll_deg=roll,
            fstop=fstop,
            prev_euler=prev_euler,
        )
        prev_euler = cam_obj.rotation_euler.copy()

        cam_obj.keyframe_insert(data_path="location", frame=frame)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        cam_obj.data.keyframe_insert(data_path="lens", frame=frame)
        cam_obj.data.dof.keyframe_insert(data_path="use_dof", frame=frame)
        cam_obj.data.dof.keyframe_insert(data_path="focus_distance", frame=frame)
        if fstop is not None:
            cam_obj.data.dof.keyframe_insert(data_path="aperture_fstop", frame=frame)

    return cam_obj
