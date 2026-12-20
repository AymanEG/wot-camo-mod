# -*- coding: utf-8 -*-
"""Spotting and unspotted-kill calculations (docs/calculations.md).

Pure functions, no game imports, so they run in the game's Python 2.7 and
in tests under Python 3.

The spotting ranges are the distance at which an enemy spots YOUR tank,
assuming the enemy has CVS at 20% (CVS in the spotting slot) and a view
range of your own tank's view range, but at least the configured minimum.
"""
from __future__ import division

# Reduction factors for an enemy with CVS in the spotting slot (CVS 20%).
CVS_FACTOR = 0.8          # applies to foliage camo
CVS_FACTOR_MOVING = 0.875  # applies to a moving vehicle's own camo

# Foliage camo (CamoF) shown on the panel: open ground, 25%, 50% and 80% bush.
FOLIAGE = (0.0, 0.25, 0.5, 0.8)

# Default minimum enemy view range (m); a setting in the garage.
DEFAULT_MIN_VIEW_RANGE = 470

# Inside 50 m a tank is always spotted, so no spotting range goes below it.
ALWAYS_SPOTTED = 50

# No tank is spotted from further than 445 m (as in iyouxin's Spotting
# Calculator V5, docs/calculations.md).
MAX_SPOT_RANGE = 445


def _clamp(value):
    return min(max(value, ALWAYS_SPOTTED), MAX_SPOT_RANGE)


def enemy_view_range(own_view_range, min_view_range=DEFAULT_MIN_VIEW_RANGE):
    """ViewRange used in the formulas: own view range, at least the minimum."""
    return max(own_view_range, min_view_range)


def spot_range_stationary(view_range, camo_still, camo_foliage=0.0):
    """SpotRange = ViewRange - ((CamoV/100) + CamoF*CVSFactor) * (ViewRange - 50)."""
    value = view_range - ((camo_still / 100) + camo_foliage * CVS_FACTOR) * (view_range - 50)
    return _clamp(value)


def spot_range_moving(view_range, camo_moving, camo_foliage=0.0):
    """SpotRange = ViewRange - ((CamoV/100)*CVSFactorMoving + CamoF*CVSFactor) * (ViewRange - 50)."""
    value = view_range - ((camo_moving / 100) * CVS_FACTOR_MOVING
                          + camo_foliage * CVS_FACTOR) * (view_range - 50)
    return _clamp(value)


# Unspotted kill range: the shell must arrive within about 1/6 s, minus 5 m
# for safety. Both numbers are fixed for every tank.
KILL_TIME = 6
KILL_SAFETY = 5


def unspotted_kill_range(shell_velocity):
    """UnspottedKillRange = ShellVelocity / 6 - 5 (velocity in m/s)."""
    return shell_velocity / KILL_TIME - KILL_SAFETY


def spotting_values(own_view_range, camo_still, camo_moving,
                    min_view_range=DEFAULT_MIN_VIEW_RANGE):
    """Spotting ranges for the panel, whole metres, each as
    [open ground, 25%, 50%, 80% bush]."""
    view = enemy_view_range(own_view_range, min_view_range)
    return {
        'enemyViewRange': int(round(view)),
        'spotStill': [int(round(spot_range_stationary(view, camo_still, f)))
                      for f in FOLIAGE],
        'spotMoving': [int(round(spot_range_moving(view, camo_moving, f)))
                       for f in FOLIAGE],
    }


def kill_ranges(shell_velocities):
    """Unspotted kill range per shell velocity, whole metres."""
    return [int(round(unspotted_kill_range(v))) for v in shell_velocities]
