# -*- coding: utf-8 -*-
"""WoT Camo Panel: tank name, camo while stationary, camo while moving, view
range, spotting ranges and unspotted kill range (docs/calculations.md) for
the tank's CURRENT setup (crew, skills, equipment, directives, consumables,
camo paint), in the garage and in battle. Ctrl + drag moves the panel; the
garage and battle positions are remembered separately.

Where the camo numbers come from:
- Garage: live from the game's own vehicle-stats code,
  gui.shared.items_parameters.params.VehicleParams(vehicle):
  invisibilityStillFactor / invisibilityMovingFactor (.current, in percent)
  and circularVisionRadius (metres). Those are built from crew, equipment
  and boosters by
  functions.getVehicleFactors, i.e. the numbers the garage stats panel shows.
  Recomputed whenever g_currentVehicle.onChanged fires (tank switch,
  equipment, crew or camo change). Each result is saved per tank (intCD) in
  mods/configs/wot-camo-panel/camo_cache.json.
- Battle: the battle client has no crew or equipment data, so we read the
  saved garage values for the tank you are in. We save again as you leave
  the garage, so it is always the setup you fight with. No base-value
  fallback on purpose: a missing entry shows "-", never a guess.

How it is shown (the same split as the MoE Calculator mod):
- Garage: injected into the garage page itself with OpenWG's
  openwg_gameface.gf_mod_inject, from the _onLoading of a garage sub-view
  (see the garage section). It comes and goes with the garage page; it is
  hidden off the plain garage screen and while the tank setup is open.
  Ctrl + drag runs in the page (camoGarage.js), which reports the final
  position in px with the viewport size.
- Battle: the battle HUD has no page to inject into, so
  res/gui/gen_resources/wot-camo-panel.json registers our own Gameface view,
  R.mods.wot_camo_panel.views.CamoPanelView (camoPanel.html), opened in a
  small window on WindowLayer.WINDOW without focus while the avatar exists.
  On Ctrl + mouse down the JS calls the dragStart command; Python then
  follows the cursor every frame until the left button is released, and
  saves the position as a fraction of the free screen space.

Runs in the game's Python 2.7. Names checked against the EU client source
(IzeBerg/wot-src, branch EU) for client 2.4.2.2.
"""
import json
import os

import BigWorld
import GUI
import Keys
from debug_utils import LOG_CURRENT_EXCEPTION, LOG_NOTE
from PlayerEvents import g_playerEvents
from frameworks.wulf import (ViewModel, ViewSettings, ViewFlags, WindowFlags,
                             WindowLayer, PositionAnchor)
from gui.impl.pub import ViewImpl, WindowImpl

from wot_camo_panel import calc

MOD_TAG = '[wot-camo-panel]'
RES_NODE = 'wot_camo_panel'
VIEW_NAME = 'CamoPanelView'

BATTLE = 'battle'
GARAGE = 'garage'

# Relative to the game folder (the client's working directory).
CONFIG_DIR = os.path.join('mods', 'configs', 'wot-camo-panel')
CACHE_FILE = os.path.join(CONFIG_DIR, 'camo_cache.json')
POSITIONS_FILE = os.path.join(CONFIG_DIR, 'positions.json')
# The built-in settings (used when Mod Menu is not installed).
SETTINGS_FILE = os.path.join(CONFIG_DIR, 'settings.json')

# Default positions as (x, y) fractions of the free space (0 = left or top,
# 1 = right or bottom), used until you drag the panel. The garage panel is no
# longer a window; camoGarage.js turns its default (and a position saved by an
# older version) into px the same way. The window surface
# is 256 x 256 with the panel 10 px in from its left and 4 px down; the panel
# is about 214 px tall. Measured on 1080p screenshots (free space 1664 x 824):
# - battle: bottom right, just left of a default-size minimap, ending above
#   the MoE box (box top y about 920 in that screenshot);
# - garage: right under the MoE box beside the tank name, left edges lined
#   up (box x 1122-1312, bottom y=264; panel is 10 px into the window).
DEFAULT_POSITIONS = {
    BATTLE: (1185.0 / 1664.0, 676.0 / 824.0),
    GARAGE: (1112.0 / 1664.0, 268.0 / 824.0),
}

# Any number bigger than the screen: moving there clamps the window to the far
# corner, which tells us how far it can move.
_FAR = 1 << 20

# ---------------------------------------------------------------- files

def _read_json(path):
    try:
        with open(path, 'rb') as fh:
            return json.load(fh)
    except (IOError, OSError, ValueError):
        return {}


def _write_json(path, data):
    try:
        if not os.path.isdir(CONFIG_DIR):
            os.makedirs(CONFIG_DIR)
        tmp = path + '.tmp'
        with open(tmp, 'wb') as fh:
            json.dump(data, fh, indent=1, sort_keys=True)
        if os.path.exists(path):
            os.remove(path)
        os.rename(tmp, path)
    except Exception:
        LOG_CURRENT_EXCEPTION()


_cache = None       # {str(intCD): {'moving': %, 'still': %, 'view': m}}
_positions = None   # {'battle': [fx, fy], 'garage': [fx, fy]}


def _camo_cache():
    global _cache
    if _cache is None:
        _cache = _read_json(CACHE_FILE)
    return _cache


def _saved_positions():
    global _positions
    if _positions is None:
        _positions = _read_json(POSITIONS_FILE)
    return _positions


# ---------------------------------------------------------------- settings

# Settings live in Aslain's Mod Menu when it is installed (most modpacks
# have it). Without it the garage panel has a gear that opens a small built-in
# settings view (camoGarage.js), saved in SETTINGS_FILE. izeberg's older Flash
# window is not used: it cannot wrap the explanation text. Settings: the minimum enemy view range, which
# cover rows the spotting table shows (open, 25%, 50%, 80% bush), and whether
# the tank's own values are shown at the bottom. Everything shown by default.
# The screen also explains the rule behind the numbers and how to move the
# panel. Bump SETTINGS_VERSION when the template changes, or the settings
# screen keeps showing the old one. Laid out for Aslain's Mod Menu (bundled
# in the download), which wraps the explanation text.
SETTINGS_LINKAGE = 'wot_camo_panel'
SETTINGS_VERSION = 4
# varName per cover row, in calc.FOLIAGE order, with its label.
COVER_SETTINGS = (('showOpen', 'Open ground'), ('show25', '25% bush'),
                  ('show50', '50% bush'), ('show80', '80% bush'))
# 'enabled' is the settings window's on/off switch for the whole mod.
_settings = {'enabled': True, 'minViewRange': calc.DEFAULT_MIN_VIEW_RANGE,
             'showTankValues': True}
_settings.update((name, True) for name, _ in COVER_SETTINGS)
_settings_registered = False


def _settings_api():
    try:
        return __import__('gui.aslainMenu', fromlist=['g_modsSettingsApi']).g_modsSettingsApi
    except Exception:
        return None


# Built-in settings: what the gear view can change, with the stepper limits.
BUILTIN_BOOLS = ['showTankValues'] + [n for n, _ in COVER_SETTINGS]
MIN_VIEW_RANGE = (300, 600, 5)   # minimum, maximum, step
_builtin = {'on': False, 'loaded': False}


def _use_builtin_settings():
    """No Mod Menu: switch to the built-in settings, loading the saved ones."""
    _builtin['on'] = True
    if _builtin['loaded']:
        return
    _builtin['loaded'] = True
    saved = _read_json(SETTINGS_FILE)
    _apply_settings(dict((k, saved[k]) for k in saved
                         if k in BUILTIN_BOOLS or k == 'minViewRange'))


def builtin_settings():
    """The settings for the gear view, or None when Mod Menu holds them."""
    if not _builtin['on']:
        return None
    values = dict((name, _settings[name]) for name in BUILTIN_BOOLS)
    values['minViewRange'] = _settings['minViewRange']
    values['viewRange'] = list(MIN_VIEW_RANGE)
    return values


def set_builtin_setting(name, value):
    """A change from the gear view: apply, save, refresh. False if refused."""
    if not _builtin['on']:
        return False
    if name in BUILTIN_BOOLS:
        _settings[name] = bool(value)
    elif name == 'minViewRange':
        low, high, step = MIN_VIEW_RANGE
        _settings[name] = int(min(max(int(round(float(value) / step)) * step, low), high))
    else:
        return False
    data = dict((k, _settings[k]) for k in BUILTIN_BOOLS)
    data['minViewRange'] = _settings['minViewRange']
    _write_json(SETTINGS_FILE, data)
    return True


def _settings_template():
    return {
        'modDisplayName': 'WoT Camo Panel',
        'enabled': True,
        'settingsVersion': SETTINGS_VERSION,
        'column1': [{
            'type': 'Label',
            'text': 'How the panel works',
        }, {
            'type': 'Label',
            'text': 'Spotted at: how close an enemy with CVS (20%) can come '
                    'before they spot you, standing or moving, in the open or '
                    'behind 25%, 50% or 80% bush.',
        }, {
            'type': 'Label',
            'text': 'The enemy is assumed to see as far as you do, but never less '
                    'than the minimum below. Results stay between 50 and 445 m.',
        }, {
            'type': 'Label',
            'text': 'Unspotted kill: the closest an enemy can be when you kill '
                    'it and still stay hidden (shell speed / 6 - 5 m).',
        }, {
            'type': 'Label',
            'text': 'Move the panel: hold Ctrl and drag it, in the garage and in '
                    'battle. Each place remembers its own spot.',
        }, {
            'type': 'NumericStepper',
            'text': 'Minimum enemy view range (m)',
            'tooltip': '{HEADER}Minimum enemy view range{/HEADER}{BODY}Spotting ranges '
                       'assume the enemy sees at least this far, even when your own '
                       'view range is shorter.{/BODY}',
            'value': calc.DEFAULT_MIN_VIEW_RANGE,
            'minimum': 300,
            'maximum': 600,
            'snapInterval': 5,
            'canManualInput': True,
            'varName': 'minViewRange',
        }, {
            'type': 'CheckBox',
            'text': 'Show current vehicle values',
            'tooltip': '{HEADER}Current vehicle values{/HEADER}{BODY}Camo, view range '
                       'and shell speeds of your tank, at the bottom of the panel. '
                       'They are the inputs of the calculated values, shown for '
                       'checking.{/BODY}',
            'value': True,
            'varName': 'showTankValues',
        }],
        'column2': [{
            'type': 'Label',
            'text': 'Spotting rows to show',
        }] + [{
            'type': 'CheckBox',
            'text': label,
            'value': True,
            'varName': name,
        } for name, label in COVER_SETTINGS],
    }


def _apply_settings(values):
    try:
        if not values:
            return
        if values.get('minViewRange') is not None:
            _settings['minViewRange'] = int(values['minViewRange'])
        for name in ['enabled', 'showTankValues'] + [n for n, _ in COVER_SETTINGS]:
            if values.get(name) is not None:
                _settings[name] = bool(values[name])
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _on_settings_changed(linkage, values):
    if linkage != SETTINGS_LINKAGE:
        return
    _apply_settings(values)
    garage_push()
    _battle_panel.push()


def register_settings():
    """Register the settings panel once; safe to call again (retries if the
    settings API was not loaded yet)."""
    global _settings_registered
    if _settings_registered:
        return
    api = _settings_api()
    if api is None:
        _use_builtin_settings()
        return
    _builtin['on'] = False
    try:
        template = _settings_template()
        saved = api.getModSettings(SETTINGS_LINKAGE, template)
        if saved:
            _apply_settings(saved)
            api.registerCallback(SETTINGS_LINKAGE, _on_settings_changed)
        else:
            _apply_settings(api.setModTemplate(SETTINGS_LINKAGE, template, _on_settings_changed))
        _settings_registered = True
    except Exception:
        LOG_CURRENT_EXCEPTION()


# ---------------------------------------------------------------- data

SHELL_LABELS = {
    'ARMOR_PIERCING': 'AP',
    'ARMOR_PIERCING_CR': 'APCR',
    'ARMOR_PIERCING_HE': 'HESH',
    'HOLLOW_CHARGE': 'HEAT',
    'HIGH_EXPLOSIVE': 'HE',
}


def tank_lengths(descr):
    """(body length, length with gun) in metres, or None if the collision
    boxes are not loaded. Same boxes and offsets the client combines in
    VehicleDescriptor.boundingRadius: chassis box and hull box (moved by the
    hull's position on the chassis) for the body; the gun's front end with the
    turret facing forward for "with gun". Z is the tank's long axis."""
    try:
        chassis_box = descr.chassis.totalBBox
        hull_box = descr.hull.hitTester.bbox
        gun_box = descr.gun.hitTester.bbox
        if not chassis_box or not hull_box or not gun_box:
            return None
        hull_z = descr.chassis.hullPosition.z
        back = min(chassis_box[0].z, hull_box[0].z + hull_z)
        front = max(chassis_box[1].z, hull_box[1].z + hull_z)
        gun_front = (hull_z + descr.hull.turretPositions[0].z
                     + descr.turret.gunPosition.z + gun_box[1].z)
        body = front - back
        with_gun = max(front, gun_front) - back
        if body <= 0:
            return None
        return round(body, 2), round(with_gun, 2)
    except Exception:
        return None


def _projectile_speed_factor():
    from items import vehicles
    return vehicles.g_cache.commonConfig['miscParams']['projectileSpeedFactor']


def shell_list(descr):
    """[(shell compactDescr, label, real velocity m/s)] in the gun's order.
    Velocity as the garage shows it: stored speed / projectileSpeedFactor."""
    factor = _projectile_speed_factor()
    return [(shot.shell.compactDescr, SHELL_LABELS.get(shot.shell.kind, shot.shell.kind),
             shot.speed / factor) for shot in descr.gun.shots]


def _hangar_descriptor():
    """Descriptor of the tank model shown in the garage, whose collision boxes
    are filled when its model is built; None if unavailable."""
    try:
        from helpers import dependency
        from skeletons.gui.shared.utils import IHangarSpace
        entity = dependency.instance(IHangarSpace).getVehicleEntity()
        return getattr(entity, 'typeDescriptor', None)
    except Exception:
        return None


def build_payload(name, camo, descr, lengths_descr, current_shell_cd=None):
    """Everything the panel shows. camo: {'still', 'moving', 'view'} or {}."""
    data = {
        'name': name,
        'camoStill': camo.get('still'),
        'camoMoving': camo.get('moving'),
        'viewRange': camo.get('view'),
        'spotStill': None,
        'spotMoving': None,
        'enemyViewRange': None,
        'showCover': [_settings[name] for name, _ in COVER_SETTINGS],
        'showTankValues': _settings['showTankValues'],
        'shellSpeed': None,
        'kill': None,
        'killShell': None,
    }
    if camo:
        data.update(calc.spotting_values(camo['view'], camo['still'], camo['moving'],
                                         _settings['minViewRange']))
    try:
        shells = shell_list(descr) if descr is not None else []
    except Exception:
        LOG_CURRENT_EXCEPTION()
        shells = []
    current = [s for s in shells if s[0] == current_shell_cd]
    if current:
        shells = current
        data['killShell'] = current[0][1]
    if shells:
        data['shellSpeed'] = [int(round(s[2])) for s in shells]
        data['kill'] = calc.kill_ranges([s[2] for s in shells])
    # Tank lengths are not used by any formula; kept for a later length row.
    lengths = tank_lengths(lengths_descr) if lengths_descr is not None else None
    if lengths is None and lengths_descr is not descr and descr is not None:
        lengths = tank_lengths(descr)
    if lengths is not None:
        data['lengthBody'], data['lengthWithGun'] = lengths
    return data


def garage_data():
    """Current values of the selected garage tank, as the garage stats show
    them. Also saves the camo and view range for battle. None when no tank is
    selected."""
    from CurrentVehicle import g_currentVehicle
    if not g_currentVehicle.isPresent():
        return None
    vehicle = g_currentVehicle.item
    from gui.shared.items_parameters.params import VehicleParams
    params = VehicleParams(vehicle)
    moving = round(params.invisibilityMovingFactor.current, 2)
    still = round(params.invisibilityStillFactor.current, 2)
    view = params.circularVisionRadius
    if isinstance(view, (tuple, list)):  # siege-mode vehicles: (normal, siege)
        view = view[0]
    view = int(round(view))
    cache = _camo_cache()
    key = str(vehicle.intCD)
    entry = {'moving': moving, 'still': still, 'view': view}
    if cache.get(key) != entry:
        cache[key] = entry
        _write_json(CACHE_FILE, cache)
    return build_payload(vehicle.shortUserName, entry, vehicle.descriptor,
                         _hangar_descriptor())


def _current_shell_cd():
    try:
        return BigWorld.player().guiSessionProvider.shared.ammo.getCurrentShellCD()
    except Exception:
        return None


def battle_data():
    """Values for the tank you are driving: camo and view range saved from the
    garage, lengths and shells from the battle tank. None outside battle."""
    descr = getattr(BigWorld.player(), 'vehicleTypeDescriptor', None)
    if descr is None:
        return None
    camo = _camo_cache().get(str(descr.type.compactDescr)) or {}
    return build_payload(descr.type.shortUserString, camo, descr, descr,
                         _current_shell_cd())


def snapshot_garage():
    """Refresh the cache from the garage without needing the panel open."""
    try:
        garage_data()
    except Exception:
        LOG_CURRENT_EXCEPTION()


# ---------------------------------------------------------------- view

class CamoPanelModel(ViewModel):

    def __init__(self, properties=1, commands=1):
        super(CamoPanelModel, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(CamoPanelModel, self)._initialize()
        self._addStringProperty('data', '')
        self.dragStart = self._addCommand('dragStart')

    def setData(self, value):
        self._setString(0, value)


def _layout_id():
    """Resolve our registered view, or -1 if the resource is missing."""
    try:
        from gui.impl.gen import R
        res_id = R.mods.dyn(RES_NODE).dyn('views').dyn(VIEW_NAME)()
    except Exception:
        res_id = -1
    return -1 if res_id is None else res_id


class CamoPanelView(ViewImpl):

    def __init__(self, layout_id, panel):
        settings = ViewSettings(layout_id, ViewFlags.VIEW, CamoPanelModel())
        super(CamoPanelView, self).__init__(settings)
        self._panel = panel

    @property
    def viewModel(self):
        return super(CamoPanelView, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(CamoPanelView, self)._onLoading(*args, **kwargs)
        self.viewModel.dragStart += self._panel.on_drag_start
        self._panel.push()

    def _finalize(self):
        try:
            self.viewModel.dragStart -= self._panel.on_drag_start
        except Exception:
            pass
        super(CamoPanelView, self)._finalize()


class CamoPanelWindow(WindowImpl):

    def __init__(self, content, panel):
        super(CamoPanelWindow, self).__init__(
            WindowFlags.WINDOW, content=content, layer=WindowLayer.WINDOW)
        self._panel = panel

    def _onReady(self):
        # Show without focus: an info panel must never take game input.
        self.show(focus=False)
        self._panel.place()


# ---------------------------------------------------------------- panel

def _cursor_logical():
    """Mouse cursor in the window system's logical GUI pixels."""
    from helpers import dependency
    from skeletons.account_helpers.settings_core import ISettingsCore
    scale = dependency.instance(ISettingsCore).interfaceScale.get() or 1.0
    width, height = GUI.screenResolution()
    cx, cy = GUI.mcursor().position  # -1..1, y up
    return ((cx + 1.0) / 2.0 * width / scale,
            (1.0 - cy) / 2.0 * height / scale)


class Panel(object):
    """One panel window for one place (battle or garage)."""

    def __init__(self, place_name, data_source):
        self.place_name = place_name
        self.data_source = data_source
        self.window = None
        self.view = None
        self.max_x = 0
        self.max_y = 0
        self._grab = None  # (dx, dy) between cursor and window corner while dragging

    @property
    def is_open(self):
        return self.window is not None

    def open(self):
        if self.window is not None:
            return
        layout = _layout_id()
        if layout < 0:
            LOG_NOTE(MOD_TAG, 'view R.mods.%s.views.%s not found; panel disabled' % (RES_NODE, VIEW_NAME))
            return
        try:
            self.view = CamoPanelView(layout, self)
            self.window = CamoPanelWindow(self.view, self)
            self.window.load()
        except Exception:
            self.window = self.view = None
            LOG_CURRENT_EXCEPTION()

    def close(self):
        self._grab = None
        window, self.window, self.view = self.window, None, None
        if window is not None:
            try:
                window.destroy()
            except Exception:
                LOG_CURRENT_EXCEPTION()

    def push(self):
        if self.view is None:
            return
        try:
            data = self.data_source() if _settings['enabled'] else None
            self.view.viewModel.setData(json.dumps(data) if data else '')
        except Exception:
            LOG_CURRENT_EXCEPTION()

    # -- position

    def place(self):
        """Put the window at the saved (or default) fraction of free space."""
        try:
            self.window.move(_FAR, _FAR, xAnchor=PositionAnchor.LEFT, yAnchor=PositionAnchor.TOP)
            self.max_x, self.max_y = self.window.position
            fx, fy = _saved_positions().get(self.place_name) or DEFAULT_POSITIONS[self.place_name]
            self._move(fx * self.max_x, fy * self.max_y)
        except Exception:
            LOG_CURRENT_EXCEPTION()

    def _move(self, x, y):
        x = int(min(max(x, 0), self.max_x))
        y = int(min(max(y, 0), self.max_y))
        self.window.move(x, y, xAnchor=PositionAnchor.LEFT, yAnchor=PositionAnchor.TOP)

    # -- Ctrl + drag

    def on_drag_start(self, *args):
        if self.window is None or self._grab is not None:
            return
        try:
            cx, cy = _cursor_logical()
            wx, wy = self.window.position
            self._grab = (cx - wx, cy - wy)
            self._drag_tick()
        except Exception:
            self._grab = None
            LOG_CURRENT_EXCEPTION()

    def _drag_tick(self):
        if self._grab is None or self.window is None:
            return
        try:
            cx, cy = _cursor_logical()
            self._move(cx - self._grab[0], cy - self._grab[1])
            if BigWorld.isKeyDown(Keys.KEY_LEFTMOUSE):
                BigWorld.callback(0.0, self._drag_tick)
                return
            self._grab = None
            self._save_position()
        except Exception:
            self._grab = None
            LOG_CURRENT_EXCEPTION()

    def _save_position(self):
        wx, wy = self.window.position
        fx = float(wx) / self.max_x if self.max_x else 0.0
        fy = float(wy) / self.max_y if self.max_y else 0.0
        positions = _saved_positions()
        positions[self.place_name] = [round(fx, 4), round(fy, 4)]
        _write_json(POSITIONS_FILE, positions)


_battle_panel = Panel(BATTLE, battle_data)


# ---------------------------------------------------------------- garage
#
# The garage panel is not a window: like the MoE Calculator mod's garage bar,
# it is injected into the garage page itself with OpenWG's
# openwg_gameface.gf_mod_inject. We patch the _onLoading of a garage sub-view
# (its presenter); every time the garage builds that sub-view we add our view
# model to it and load camoGarage.js / .css into the page. The panel then
# comes and goes with the garage page. Listeners are re-armed on every mount,
# because leaving a battle rebuilds the garage and drops them.
#
# Sub-views tried in order. The MoE Calculator uses the vehicle params and
# statistics sub-views and the Garage Progress Bar the crew and loadout ones,
# so we take others, and never one that already carries a mod.
GARAGE_WIDGET = 'WotCamoPanel'
GARAGE_PROP = 'wotCamoPanel'
GARAGE_COUI = 'coui://gui/gameface/mods/wot-camo-panel/camoPanel'
INJECT_FIELD = 'ModInjectModel'
_GARAGE_HOSTS = (
    ('vehicle menu', 'gui.impl.lobby.hangar.presenters.vehicle_menu_presenter',
     'VehicleMenuPresenter'),
    ('vehicle inventory', 'gui.impl.lobby.hangar.presenters.vehicle_inventory_presenter',
     'VehicleInventoryPresenter'),
)

_garage = {
    'host': None,    # name of the sub-view we live in (never changes once chosen)
    'host_vm': None,  # that sub-view's view model
    'vm': None,       # our CamoGarageModel on it
    'rev': 0,         # push counter
}


class CamoGarageModel(ViewModel):
    """Our model on the garage sub-view: 'data' (JSON for camoGarage.js),
    'rev' (push counter), and the commands 'setPosition' (after a Ctrl + drag)
    and 'setSetting' (from the built-in settings view)."""

    def __init__(self, properties=2, commands=2):
        super(CamoGarageModel, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(CamoGarageModel, self)._initialize()
        self._addStringProperty('data', '')
        self._addNumberProperty('rev', 0)
        self.setPosition = self._addCommand('setPosition')
        self.setSetting = self._addCommand('setSetting')

    def setData(self, value):
        self._setString(0, value)

    def setRev(self, value):
        self._setNumber(1, value)


def _in_garage():
    """True only while the plain garage screen is the visible lobby view (not
    the store, tech tree and so on). Same check as the MoE Calculator mod: the
    DefaultHangarState id ends in 'hangar/{root}'."""
    try:
        from gui.Scaleform.lobby_entry import getLobbyStateMachine
        machine = getLobbyStateMachine()
        state = machine.visibleState if machine is not None else None
        return state is not None and (state.getStateID() or '').endswith('hangar/{root}')
    except Exception:
        return False


def _setup_closed():
    """False while the tank setup (equipment, ammo) overlay is open; the
    sub-view stays mounted under it, so we hide the panel then."""
    try:
        from helpers import dependency
        from skeletons.gui.game_control import ILoadoutController
        return dependency.instance(ILoadoutController).interactor is None
    except Exception:
        return True


def _lobby_alive():
    try:
        from gui.Scaleform.lobby_entry import getLobbyStateMachine
        return getLobbyStateMachine() is not None
    except Exception:
        return False


def _has_inject_model(vm):
    """True when a mod (another one, or us) already injected into this
    sub-view: the model tree then holds a ModInjectModel field."""
    try:
        return ('"%s"' % INJECT_FIELD) in vm.proxy.toString()
    except Exception:
        return False


def _arg(args, key):
    """Read key from the map a JS command sends (dict or Wulf map)."""
    if not args:
        return 0
    a = args[0]
    try:
        value = a.get(key) if hasattr(a, 'get') else None
        return int(value or 0)
    except Exception:
        return 0


def _on_garage_set_position(*args):
    """Ctrl + drag ended in the garage: save [x, y, viewport w, h] in px."""
    try:
        x, y, w, h = [_arg(args, k) for k in ('x', 'y', 'w', 'h')]
        if w <= 0 or h <= 0:
            return
        positions = _saved_positions()
        positions[GARAGE] = [x, y, w, h]
        _write_json(POSITIONS_FILE, positions)
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _on_garage_set_setting(*args):
    """The built-in settings view changed {name, value}."""
    try:
        a = args[0] if args else None
        name = a.get('name') if a is not None and hasattr(a, 'get') else None
        value = a.get('value') if a is not None and hasattr(a, 'get') else None
        if name is None or value is None:
            return
        if set_builtin_setting(str(name), value):
            garage_push()
            _battle_panel.push()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _garage_position():
    """(pos, legacy) for the JS: pos is [x, y, w, h] px once dragged here;
    legacy is the old window position (fractions of free space), from an
    older version's save or the default, until then."""
    saved = _saved_positions().get(GARAGE)
    if isinstance(saved, list) and len(saved) == 4:
        return saved, None
    if isinstance(saved, list) and len(saved) == 2:
        return None, saved
    return None, list(DEFAULT_POSITIONS[GARAGE])


def garage_push():
    """Rebuild the garage panel's data and send it to the page."""
    vm = _garage['vm']
    if vm is None:
        return
    if not _lobby_alive():
        _garage_detach()
        return
    try:
        visible = _settings['enabled'] and _in_garage() and _setup_closed()
        panel = garage_data() if visible else None
        pos, legacy = _garage_position()
        payload = {'visible': bool(visible and panel), 'panel': panel,
                   'pos': pos, 'legacy': legacy, 'settings': builtin_settings()}
        _garage['rev'] = (_garage['rev'] + 1) & 0x7fffffff
        with vm.transaction() as tx:
            tx.setRev(_garage['rev'])
            tx.setData(json.dumps(payload))
        # Nested model changes may not reach the page on their own; touching
        # the host model makes it sync (as the MoE Calculator does).
        host_vm = _garage['host_vm']
        if host_vm is not None:
            try:
                with host_vm.transaction():
                    pass
            except Exception:
                pass
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _garage_attach(name, host_vm):
    """Inject the panel into this sub-view; True when done."""
    try:
        import openwg_gameface
        openwg_gameface.gf_mod_inject(
            host_vm, GARAGE_WIDGET,
            styles=[GARAGE_COUI + '/camoPanel.css', GARAGE_COUI + '/camoGarage.css'],
            modules=[GARAGE_COUI + '/camoGarage.js'])
        vm = CamoGarageModel()
        vm.setPosition += _on_garage_set_position
        vm.setSetting += _on_garage_set_setting
        host_vm._addViewModelProperty(GARAGE_PROP, vm)
        _garage.update(host=name, host_vm=host_vm, vm=vm)
        LOG_NOTE(MOD_TAG, 'garage panel injected into the %s' % name)
        return True
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return False


def _garage_detach():
    _garage.update(host=None, host_vm=None, vm=None)


def _on_garage_mount(name, host_vm):
    """A candidate sub-view was built. Inject into it if it is ours (or we
    have none yet and it is free), then push."""
    _arm_garage_listeners()
    if _garage['host'] not in (None, name):
        return
    if host_vm is _garage['host_vm']:
        garage_push()
        return
    if _has_inject_model(host_vm):
        LOG_NOTE(MOD_TAG, 'the %s already carries a mod; not injecting there' % name)
        return
    if _garage_attach(name, host_vm):
        garage_push()


def _patch_garage_hosts():
    for name, module_path, class_name in _GARAGE_HOSTS:
        try:
            presenter = getattr(__import__(module_path, fromlist=[class_name]), class_name)
        except Exception:
            LOG_NOTE(MOD_TAG, 'garage sub-view %s not found' % class_name)
            continue
        if getattr(presenter, '_wot_camo_panel_patched', False):
            continue

        def make(original, host_name):
            def _onLoading(self, *args, **kwargs):
                original(self, *args, **kwargs)
                try:
                    _on_garage_mount(host_name, self.getViewModel())
                except Exception:
                    LOG_CURRENT_EXCEPTION()
            return _onLoading

        presenter._onLoading = make(presenter._onLoading, name)
        presenter._wot_camo_panel_patched = True


def _on_garage_event(*args, **kwargs):
    # Tank switch, equipment, crew or camo change; setup overlay opened or
    # closed; lobby screen changed: refresh (or hide) the panel.
    try:
        if _garage['vm'] is not None:
            garage_push()
        else:
            snapshot_garage()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _garage_listener_holders():
    from CurrentVehicle import g_currentVehicle
    from helpers import dependency
    from skeletons.gui.game_control import ILoadoutController
    from gui.Scaleform.lobby_entry import getLobbyStateMachine
    return (
        ('vehicle', lambda: g_currentVehicle, 'onChanged'),
        ('tank setup', lambda: dependency.instance(ILoadoutController), 'onInteractorUpdated'),
        ('lobby screen', getLobbyStateMachine, 'onVisibleRouteChanged'),
    )


def _arm_garage_listeners():
    """Subscribe to the garage events if not already subscribed. Safe to call
    on every mount."""
    try:
        holders = _garage_listener_holders()
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return
    for label, get_holder, attr in holders:
        try:
            holder = get_holder()
            event = getattr(holder, attr, None) if holder is not None else None
            if event is not None and _on_garage_event not in event:
                event += _on_garage_event
                setattr(holder, attr, event)
        except Exception:
            LOG_CURRENT_EXCEPTION()
    register_settings()


def _on_account_ready(*args, **kwargs):
    _arm_garage_listeners()
    snapshot_garage()


def _on_account_left(*args, **kwargs):
    # Last snapshot as we leave the garage: the setup we fight with.
    snapshot_garage()
    _garage_detach()


# ---------------------------------------------------------------- battle

def _on_shell_changed(*args, **kwargs):
    _battle_panel.push()


def _ammo_ctrl():
    try:
        return BigWorld.player().guiSessionProvider.shared.ammo
    except Exception:
        return None


def _on_avatar_ready():
    ammo = _ammo_ctrl()
    if ammo is not None:
        ammo.onCurrentShellChanged += _on_shell_changed
    _battle_panel.open()
    _battle_panel.push()
    # The tank model (and its collision boxes) may finish loading a moment
    # after the avatar is ready; push again shortly so the lengths appear.
    BigWorld.callback(3.0, _battle_panel.push)


def _on_avatar_left(*args, **kwargs):
    ammo = _ammo_ctrl()
    if ammo is not None:
        try:
            ammo.onCurrentShellChanged -= _on_shell_changed
        except Exception:
            pass
    _battle_panel.close()


# Called by the game's mod loader (gui/mods/__init__.py).
def init():
    g_playerEvents.onAccountShowGUI += _on_account_ready
    g_playerEvents.onAccountBecomeNonPlayer += _on_account_left
    g_playerEvents.onAvatarReady += _on_avatar_ready
    g_playerEvents.onAvatarBecomeNonPlayer += _on_avatar_left
    register_settings()
    _patch_garage_hosts()
    LOG_NOTE(MOD_TAG, 'loaded')


def fini():
    g_playerEvents.onAccountShowGUI -= _on_account_ready
    g_playerEvents.onAccountBecomeNonPlayer -= _on_account_left
    g_playerEvents.onAvatarReady -= _on_avatar_ready
    g_playerEvents.onAvatarBecomeNonPlayer -= _on_avatar_left
    _garage_detach()
    _battle_panel.close()
