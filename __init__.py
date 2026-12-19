# SPDX-License-Identifier: GPL-3.0-or-later
# Classic Sculpt Menu - brings back the Blender 4 sculpt toolbar.
# Classic icons from Blender 4.2.0. See NOTICE.md for source, credits and license terms.

import json
import os

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bl_ui.properties_paint_common import BrushAssetShelf
from bpy.app.handlers import persistent
from bl_ui.space_toolsystem_common import ToolDef


ICON_DIR = os.path.join(os.path.dirname(__file__), "icons")
ESSENTIALS = "brushes/essentials_brushes-mesh_sculpt.blend/Brush/"
PREFIX = "classic_sculpt."
ESSENTIALS_FILE = os.path.normcase(os.path.normpath(os.path.join(
    bpy.utils.system_resource('DATAFILES', path='assets'), ESSENTIALS.split('/Brush/')[0])))
USER_TOOL = "_classic_sculpt_user_tool"  # association only, never a default brush

# The Blender 4.2 sculpt toolbar, top to bottom:
# (key, label, icon, essentials brush asset in Blender 5.3, brush type)
CLASSIC_BRUSHES = [
    ("draw", "Draw", "draw", "Draw", "DRAW"),
    ("draw_sharp", "Draw Sharp", "draw_sharp", "Draw Sharp", "DRAW_SHARP"),
    ("clay", "Clay", "clay", "Clay", "CLAY"),
    ("clay_strips", "Clay Strips", "clay_strips", "Clay Strips", "CLAY_STRIPS"),
    ("clay_thumb", "Clay Thumb", "clay_thumb", "Clay Thumb", "CLAY_THUMB"),
    ("layer", "Layer", "layer", "Layer", "LAYER"),
    ("inflate", "Inflate", "inflate", "Inflate/Deflate", "INFLATE"),
    ("blob", "Blob", "blob", "Blob", "BLOB"),
    ("crease", "Crease", "crease", "Crease Polish", "CREASE"),
    ("smooth", "Smooth", "smooth", "Smooth", "SMOOTH"),
    ("flatten", "Flatten", "flatten", "Flatten/Contrast", "PLANE"),
    ("fill", "Fill", "fill", "Fill/Deepen", "PLANE"),
    ("scrape", "Scrape", "scrape", "Scrape/Fill", "PLANE"),
    ("multiplane_scrape", "Multi-plane Scrape", "multiplane_scrape", "Scrape Multiplane", "MULTIPLANE_SCRAPE"),
    ("pinch", "Pinch", "pinch", "Pinch/Magnify", "PINCH"),
    ("grab", "Grab", "grab", "Grab", "GRAB"),
    ("elastic_deform", "Elastic Deform", "elastic_deform", "Elastic Grab", "ELASTIC_DEFORM"),
    ("snake_hook", "Snake Hook", "snake_hook", "Snake Hook", "SNAKE_HOOK"),
    ("thumb", "Thumb", "thumb", "Thumb", "THUMB"),
    ("pose", "Pose", "pose", "Pose", "POSE"),
    ("nudge", "Nudge", "nudge", "Nudge", "NUDGE"),
    ("rotate", "Rotate", "rotate", "Twist", "ROTATE"),
    ("slide_relax", "Slide Relax", "topology", "Relax Slide", "TOPOLOGY"),
    ("boundary", "Boundary", "boundary", "Boundary", "BOUNDARY"),
    ("cloth", "Cloth", "cloth", "Drag Cloth", "CLOTH"),
    ("simplify", "Simplify", "simplify", "Density", "SIMPLIFY"),
    ("mask", "Mask", "mask", "Mask", "MASK"),
    ("draw_face_sets", "Draw Face Sets", "draw_face_sets", "Face Set Paint", "DRAW_FACE_SETS"),
    ("displacement_eraser", "Multires Displacement Eraser", "displacement_eraser",
     "Erase Multires Displacement", "DISPLACEMENT_ERASER"),
    ("displacement_smear", "Multires Displacement Smear", "displacement_smear",
     "Smear Multires Displacement", "DISPLACEMENT_SMEAR"),
    ("paint", "Paint", "paint", "Paint Hard", "PAINT"),
    ("smear", "Smear", "smear", "Smear", "SMEAR"),
]

# Brush types that only exist in Blender 5: one extra group at the bottom of the toolbar.
NEW_BRUSHES = [
    ("scene_project", "Scene Project", "brush.sculpt", "Scene Project", "SCENE_PROJECT"),
    ("blur", "Blur", "brush.sculpt", "Blur", "BLUR"),
]
NEW_KEYS = {b[0] for b in NEW_BRUSHES}
ALL_BRUSHES = CLASSIC_BRUSHES + NEW_BRUSHES

KEYS = [b[0] for b in ALL_BRUSHES]
ASSET_OF = {b[0]: b[3] for b in ALL_BRUSHES}
LABEL_OF = {b[0]: b[1] for b in ALL_BRUSHES}
KEY_OF_ASSET = {b[3]: b[0] for b in ALL_BRUSHES}

# Blender 4.2 sculpt brush defaults, translated to Blender 5.3 property names.
# Brushes whose Blender 5.3 version differs are remade as separate brushes with these values.
# The Blender 5.3 brushes themselves are never changed.
# Source: Blender 4.2 brush.cc BKE_brush_sculpt_reset() + brush_defaults() + DNA_brush_defaults.h.
# Every 4.2 startup sculpt brush was reset with these (versioning_defaults.cc).

RED = (0.877, 0.142, 0.117, 0.9)
BLUE = (0.0, 0.5, 1.0, 0.9)
YELLOW = (1.0, 0.95, 0.005, 0.9)
WHITE = (0.75, 0.75, 0.75, 0.9)
ORANGE = (1.0, 0.5, 0.1, 0.9)
DEF_ADD = (1.0, 0.39, 0.39, 0.9)
DEF_SUB = (0.39, 0.39, 1.0, 0.9)

BASE = {
    "strength": 0.5,
    "spacing": 10,
    "hardness": 0.0,
    "auto_smooth_factor": 0.0,
    "topology_rake_factor": 0.0,
    "crease_pinch_factor": 0.5,
    "normal_radius_factor": 0.5,
    "area_radius_factor": 0.5,
    "sculpt_plane": 'AREA',
    "plane_offset": 0.0,
    "normal_weight": 0.0,
    "use_pressure_strength": True,
    "use_pressure_size": False,
    "stroke_method": 'SPACE',
    "use_space_attenuation": True,
    "use_accumulate": False,
    "direction": 'ADD',
    "curve_distance_falloff_preset": 'SMOOTH',
    "tip_roundness": 1.0,
    "tip_scale_x": 1.0,
    "falloff_shape": 'SPHERE',
    "jitter": 0.0,
    "smooth_stroke_radius": 75,
    "smooth_stroke_factor": 0.9,
    "use_smooth_stroke": False,
    "rate": 0.1,
    "invert_to_scrape_fill": False,
    "use_frontface": False,
    "use_original_normal": False,
    "use_original_plane": False,
    "use_plane_trim": False,
    "use_persistent": False,
    "disconnected_distance_max": 0.1,
}

DOTS = {"use_pressure_strength": False, "stroke_method": 'DOTS', "use_space_attenuation": False}

PER_TOOL = {
    "draw": {"cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "draw_sharp": {"direction": 'SUBTRACT', "curve_distance_falloff_preset": 'POW4', "spacing": 5,
                   "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "clay": {"use_pressure_size": True, "spacing": 3, "auto_smooth_factor": 0.25,
             "normal_radius_factor": 0.75, "hardness": 0.65,
             "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "clay_strips": {"use_accumulate": True, "use_pressure_size": True, "use_space_attenuation": False,
                    "strength": 0.6, "spacing": 5, "normal_radius_factor": 1.55, "tip_roundness": 0.18,
                    "curve_distance_falloff_preset": 'SMOOTHER',
                    "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "clay_thumb": {"strength": 0.5, "normal_radius_factor": 1.0, "spacing": 6, "hardness": 0.5,
                   "use_pressure_size": True, "use_space_attenuation": False,
                   "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "layer": {"use_space_attenuation": False, "hardness": 0.35, "strength": 1.0, "height": 0.05,
              "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "inflate": {"cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "blob": {"cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "crease": {"direction": 'SUBTRACT', "strength": 0.25,
               "cursor_color_add": BLUE, "cursor_color_subtract": BLUE},
    "smooth": {"use_space_attenuation": False, "spacing": 5, "strength": 0.7,
               "surface_smooth_shape_preservation": 0.5, "surface_smooth_current_vertex": 0.5,
               "surface_smooth_iterations": 4,
               "cursor_color_add": RED, "cursor_color_subtract": RED},
    "flatten": {"plane_inversion_mode": 'INVERT_DISPLACEMENT', "plane_height": 1.0, "plane_depth": 1.0,
                "cursor_color_add": RED, "cursor_color_subtract": RED},
    "fill": {"strength": 0.7, "spacing": 7, "use_accumulate": True,
             "plane_inversion_mode": 'SWAP_DEPTH_AND_HEIGHT', "plane_height": 0.0, "plane_depth": 1.0,
             "cursor_color_add": RED, "cursor_color_subtract": RED},
    "scrape": {"strength": 0.7, "spacing": 7, "use_accumulate": True,
               "plane_inversion_mode": 'SWAP_DEPTH_AND_HEIGHT', "plane_height": 1.0, "plane_depth": 0.0,
               "cursor_color_add": RED, "cursor_color_subtract": RED},
    "multiplane_scrape": {"use_multiplane_scrape_dynamic": True, "show_multiplane_scrape_planes_preview": True,
                          "strength": 0.7, "normal_radius_factor": 0.7, "multiplane_scrape_angle": 60.0,
                          "spacing": 5, "cursor_color_add": RED, "cursor_color_subtract": RED},
    "pinch": {"cursor_color_add": YELLOW, "cursor_color_subtract": YELLOW},
    "grab": dict(DOTS, strength=0.4, cursor_color_add=YELLOW, cursor_color_subtract=YELLOW),
    "elastic_deform": dict(DOTS, elastic_deform_volume_preservation=0.4, elastic_deform_type='GRAB_TRISCALE',
                           cursor_color_add=YELLOW, cursor_color_subtract=YELLOW),
    "snake_hook": {"strength": 1.0, "rake_factor": 1.0,
                   "cursor_color_add": YELLOW, "cursor_color_subtract": YELLOW},
    "thumb": dict(DOTS, cursor_color_add=YELLOW, cursor_color_subtract=YELLOW),
    "pose": dict(DOTS, pose_smooth_iterations=4, pose_ik_segments=1, use_pose_ik_anchored=True,
                 use_connected_only=True, cursor_color_add=YELLOW, cursor_color_subtract=YELLOW),
    "nudge": {"cursor_color_add": YELLOW, "cursor_color_subtract": YELLOW},
    "rotate": {"strength": 1.0, "cursor_color_add": YELLOW, "cursor_color_subtract": YELLOW},
    "slide_relax": {"spacing": 10, "strength": 1.0, "slide_deform_type": 'DRAG',
                    "cursor_color_add": YELLOW, "cursor_color_subtract": YELLOW},
    "boundary": dict(DOTS, curve_distance_falloff_preset='CONSTANT',
                     cursor_color_add=YELLOW, cursor_color_subtract=YELLOW),
    "cloth": {"cloth_mass": 1.0, "cloth_damping": 0.01, "cloth_sim_limit": 2.5, "cloth_sim_falloff": 0.75,
              "cloth_deform_type": 'DRAG', "use_pressure_strength": False, "use_pressure_size": False,
              "cursor_color_add": ORANGE, "cursor_color_subtract": ORANGE},
    "simplify": {"cursor_color_add": WHITE, "cursor_color_subtract": WHITE},
    "mask": {"cursor_color_add": WHITE, "cursor_color_subtract": WHITE},
    "draw_face_sets": dict(DOTS, strength=0.5, cursor_color_add=WHITE, cursor_color_subtract=WHITE),
    "displacement_eraser": {"curve_distance_falloff_preset": 'SMOOTHER', "spacing": 10, "strength": 1.0,
                            "cursor_color_add": WHITE, "cursor_color_subtract": WHITE},
    "displacement_smear": {"strength": 1.0, "spacing": 5, "hardness": 0.7, "use_pressure_strength": False,
                           "use_space_attenuation": False, "curve_distance_falloff_preset": 'SMOOTHER',
                           "cursor_color_add": WHITE, "cursor_color_subtract": WHITE},
    "paint": {"hardness": 0.4, "spacing": 10, "strength": 1.0, "flow": 1.0, "density": 1.0,
              "use_space_attenuation": False, "color": (0.0, 0.0, 0.0), "secondary_color": (1.0, 1.0, 1.0),
              "cursor_color_add": WHITE, "cursor_color_subtract": WHITE},
    "smear": {"strength": 0.6, "spacing": 5, "use_pressure_strength": False, "use_space_attenuation": False,
              "curve_distance_falloff_preset": 'SPHERE',
              "cursor_color_add": DEF_ADD, "cursor_color_subtract": DEF_SUB},
}

# 4.2 brush names where they differ from the tool name.
CLASSIC_NAME = {"flatten": "Flatten/Contrast", "fill": "Fill/Deepen", "scrape": "Scrape/Peaks"}

# Tools whose Blender 5.3 brush differs from 4.2 (checked against the 4.2 source);
# used to hide those 5.3 defaults in the classic brush selector.
KNOWN_REMADE = {
    "clay", "clay_strips", "flatten", "fill", "multiplane_scrape", "thumb", "nudge",
    "slide_relax", "cloth", "simplify", "mask", "draw_face_sets", "displacement_eraser",
    "displacement_smear", "paint", "smear",
}

CLASSIC_TAG = "_classic_sculpt_tool"     # custom property on our remade brushes
SLOTS_PROP = "_classic_sculpt_slots"     # scene custom property (hidden: starts with "_")
DEFAULT_TYPE = {b[0]: b[4] for b in ALL_BRUSHES}


class _State:
    on = False
    original = None        # the Blender 5 tool list, kept untouched for restoring
    classic_tools = None   # our ToolDefs
    last_tool = {}         # workspace session_uid -> last tool
    selected = {}          # workspace session_uid -> classic button key
    sculpt_patch = None    # activation wrapper and docked shelf poll
    slots = {}             # scene session_uid -> tool slots
    warnings = set()
    maintenance = 0
    keymap_names = set()   # tool keymaps we made in the add-on key configuration
    header_patch = None    # (wrapper, predecessor) for this enable cycle
    new_tools = []         # ToolDefs for brush types that are new in Blender 5
    ws_ids = set()
    needs_local = {}       # key -> Blender 5.3 brush differs from 4.2 (checked once)
    before_mask = {}       # workspace session_uid -> previous tool


# Blender 4.2: Shift+Space opens the tool popup (5.3 opens the asset shelf there).
TOOL_KEYMAP = (
    ("wm.toolbar", {"type": 'SPACE', "value": 'PRESS', "shift": True}, None),
)


# -----------------------------------------------------------------------------
# Helpers

def _prefs():
    addon = bpy.context.preferences.addons.get(__package__)
    return addon.preferences if addon else None


def _pref(name, default):
    p = _prefs()
    return getattr(p, name, default) if p else default


def _tools_list():
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    return VIEW3D_PT_tools_active._tools['SCULPT']


def _item_ids(item):
    if isinstance(item, ToolDef):
        return {item.idname}
    if isinstance(item, (tuple, list)):
        return {t.idname for t in item if isinstance(t, ToolDef)}
    return set()


def _is_new_brush_item(item):
    """The Blender 5 brush tool(s) and brush tool generators."""
    if item is not None and callable(item) and not isinstance(item, ToolDef):
        return True
    return any(i == "builtin.brush" or i.startswith("builtin_brush.") for i in _item_ids(item))


def _is_primitive_item(item):
    return any(i.startswith("builtin.primitive_") for i in _item_ids(item))


def _make_tooldef(key, label, icon, asset, kc_default, kc_addon):
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    if key in NEW_KEYS:
        icon_path = icon  # Blender 5's own icon
        description = "{:s} (new in Blender 5, uses the \"{:s}\" brush)".format(label, asset)
    else:
        icon_path = os.path.join(ICON_DIR, "brush.sculpt." + icon)
        description = "Classic {:s} tool (uses the \"{:s}\" brush)".format(label, asset)
    tool = ToolDef.from_dict(dict(
        idname=PREFIX + key,
        label=label,
        description=description,
        icon=icon_path,
        options={'USE_BRUSHES'},
        keymap=TOOL_KEYMAP if kc_addon is not None else None,
    ))
    if kc_addon is not None:
        # Keymap "3D View Tool: Sculpt, Classic <label>" in the add-on key configuration.
        VIEW3D_PT_tools_active._km_action_simple(
            kc_default, kc_addon, "Sculpt", "Classic " + label, tool.keymap)
        _State.keymap_names.add(tool.keymap[0])
    return tool


def _make_tooldefs():
    keyconfigs = bpy.context.window_manager.keyconfigs
    kc_default, kc_addon = keyconfigs.default, keyconfigs.addon
    _State.new_tools = [_make_tooldef(k, l, i, a, kc_default, kc_addon) for k, l, i, a, _t in NEW_BRUSHES]
    return [_make_tooldef(k, l, i, a, kc_default, kc_addon) for k, l, i, a, _t in CLASSIC_BRUSHES]


def _remove_keymaps():
    kc_addon = bpy.context.window_manager.keyconfigs.addon
    if kc_addon is not None:
        for name in _State.keymap_names:
            km = kc_addon.keymaps.get(name)
            if km is not None:
                kc_addon.keymaps.remove(km)
    _State.keymap_names.clear()


def _build_classic(original, keep_new_tools):
    rest = []
    for item in original:
        if _is_new_brush_item(item):
            continue
        if not keep_new_tools and _is_primitive_item(item):
            continue
        if item is None and (not rest or rest[-1] is None):
            continue
        rest.append(item)
    while rest and rest[-1] is None:
        rest.pop()
    if _pref("show_new_brushes", True) and _State.new_tools:
        rest += [None, _new_buttons]
    return [_classic_buttons, None] + rest


def _redraw():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            area.tag_redraw()


def _override(win):
    for area in win.screen.areas:
        if area.type == 'VIEW_3D':
            region = next((r for r in area.regions if r.type == 'WINDOW'), None)
            if region is not None:
                return bpy.context.temp_override(window=win, screen=win.screen, area=area, region=region)
    return None


def _is_essentials(brush):
    if brush is None or brush.library is None:
        return False
    path = bpy.path.abspath(brush.library.filepath)
    return os.path.normcase(os.path.normpath(path)) == ESSENTIALS_FILE


def _key_for_type(btype, name, current=None):
    """Match the actual type first. In Blender 5 the three plane tools share PLANE."""
    matches = [k for k in KEYS if DEFAULT_TYPE[k] == btype]
    if len(matches) <= 1:
        return matches[0] if matches else None
    low = name.casefold()
    for k in matches:
        if low.startswith((ASSET_OF[k].casefold(), CLASSIC_NAME.get(k, LABEL_OF[k]).casefold())):
            return k
    hits = [k for k in matches if k in low]
    if len(hits) == 1:
        return hits[0]
    return current if current in matches else matches[0]


def _classic_for_brush(brush, current=None):
    if brush is None:
        return None
    btype = brush.sculpt_brush_type
    if brush.library is None:
        for prop in (USER_TOOL, CLASSIC_TAG):
            tag = brush.get(prop)
            if isinstance(tag, str) and DEFAULT_TYPE.get(tag) == btype:
                return tag
    key = KEY_OF_ASSET.get(brush.name)
    if key and DEFAULT_TYPE[key] == btype and _is_essentials(brush):
        return key
    return _key_for_type(btype, brush.name, current)


def _activate_ref(win, lib_type, lib_id, rel_id):
    ctx = _override(win)
    if ctx is None:
        return False
    try:
        with ctx:
            result = bpy.ops.brush.asset_activate(
                asset_library_type=lib_type,
                asset_library_identifier=lib_id,
                relative_asset_identifier=rel_id,
            )
        return 'FINISHED' in result
    except Exception as ex:
        print("Classic Sculpt Menu: could not activate brush", rel_id, ex)
        return False


# Names of Blender 4.2's own sculpt brushes. Every file saved in 4.2 or older carries
# these as ordinary (non-asset) brushes; Blender 5 keeps them as they are.
NAME_42 = {key: (label,) for key, label in LABEL_OF.items() if key not in NEW_KEYS}
NAME_42.update({key: (name,) for key, name in CLASSIC_NAME.items()})
NAME_42.update({"inflate": ("Inflate/Deflate",), "pinch": ("Pinch/Magnify",),
                "draw": ("Draw", "SculptDraw")})  # "SculptDraw" in files from 2.8x - 4.x


def _is_old_42_brush(brush, key):
    """A file's own 4.2 brush for this tool: same name and type, made for Sculpt Mode."""
    return (brush.library is None and brush.asset_data is None
            and CLASSIC_TAG not in brush and USER_TOOL not in brush
            and key in NAME_42 and brush.name in NAME_42[key]
            and getattr(brush, "use_paint_sculpt", False)
            and brush.sculpt_brush_type == DEFAULT_TYPE[key])


def _find_local_brush(key):
    """The 4.2 brush of a tool in this file: our remake, or the file's own 4.2 brush
    (an old file opened in Blender 5). Read-only: safe to call while drawing."""
    old = None
    for brush in bpy.data.brushes:
        if brush.library is not None:
            continue
        if (brush.get(CLASSIC_TAG) == key and USER_TOOL not in brush
                and brush.use_paint_sculpt and brush.sculpt_brush_type == DEFAULT_TYPE[key]):
            return brush
        if old is None and _is_old_42_brush(brush, key):
            old = brush
    return old


def _adopt_brush(brush, key):
    """Make an old file's own 4.2 brush the tool's brush, as Blender 4.2 did. Its
    settings are kept; it only becomes an asset, so Blender 5 can select it."""
    if brush.get(CLASSIC_TAG) == key:
        return
    brush[CLASSIC_TAG] = key
    if brush.asset_data is None:
        try:
            brush.asset_mark()
        except Exception as ex:
            print("Classic Sculpt Menu: could not mark brush as asset", ex)
    brush.use_fake_user = True



def _wanted(key):
    settings = dict(BASE)
    settings.update(PER_TOOL.get(key, {}))
    return settings


def _same(current, wanted):
    if isinstance(wanted, (tuple, list)):
        current = tuple(current)
        return len(current) >= len(wanted) and all(
            abs(float(x) - float(y)) < 2e-3 for x, y in zip(current, wanted))
    if isinstance(wanted, float):
        return abs(float(current) - wanted) < 2e-3
    return current == wanted


def _direction_applies(brush, wanted):
    # 4.2 "direction" was add/subtract; Blender 5 names it per brush type
    # (Inflate/Deflate, Smooth/Enhance, ...). Only compare where it is add/subtract.
    return wanted == 'SUBTRACT' or brush.direction in {'ADD', 'SUBTRACT'}


def _differs_from_42(brush, key):
    if key in NEW_KEYS:
        return False  # did not exist in 4.2: Blender 5's brush is used as it is
    for attr, wanted in _wanted(key).items():
        if attr == "direction":
            if _direction_applies(brush, wanted) and brush.direction != wanted:
                return True
            continue
        if hasattr(brush, attr) and not _same(getattr(brush, attr), wanted):
            return True
    return False


def _apply_42(brush, key):
    for attr, wanted in _wanted(key).items():
        if attr == "direction" and not _direction_applies(brush, wanted):
            continue
        try:
            setattr(brush, attr, wanted)
        except Exception as ex:
            print("Classic Sculpt Menu: could not set", attr, ex)


def _needs_local(key, brush=None):
    """True when Blender 5.3's brush for this tool is not the 4.2 one."""
    if _find_local_brush(key) is not None:
        return True
    value = _State.needs_local.get(key)
    if value is None and _is_essentials(brush) and brush.name == ASSET_OF[key]:
        value = _differs_from_42(brush, key)
        _State.needs_local[key] = value
    return bool(value)


def _is_replaced_default(brush, key):
    """Blender 5.3's default brush for a tool whose 4.2 version we remade."""
    return (key in ASSET_OF and brush is not None and brush.library is not None
            and brush.name == ASSET_OF[key] and _is_essentials(brush) and _needs_local(key, brush))


def _make_local_brush(key, src):
    """Remake a 4.2 brush as a separate brush in this .blend file. It is an ordinary
    brush asset: it works in any Blender 5.3, with or without this add-on."""
    brush = src.copy()
    name = CLASSIC_NAME.get(key, LABEL_OF[key])
    if any(b.library is None and b.name == name and b != brush for b in bpy.data.brushes):
        name += " (Sculpt)"  # e.g. a Texture Paint "Smear" in an old file: avoid "Smear.001"
    brush.name = name
    brush[CLASSIC_TAG] = key
    _apply_42(brush, key)
    try:
        brush.asset_mark()
        brush.asset_data.description = "Blender 4.2 default {:s} brush (Classic Sculpt Menu)".format(LABEL_OF[key])
    except Exception as ex:
        print("Classic Sculpt Menu: could not mark brush as asset", ex)
    brush.use_fake_user = True
    _State.needs_local[key] = True
    return brush


def _scene_slots(scene):
    return _State.slots.setdefault(scene.session_uid, {})


def _slot_is_replaced_default(slot, key):
    return (slot[0] == 'ESSENTIALS' and slot[2] == ESSENTIALS + ASSET_OF[key]
            and _needs_local(key))


def _activate_for_tool(win, key):
    """Give a tool its brush: the one last used with it, else its 4.2 brush."""
    sculpt = win.scene.tool_settings.sculpt
    slots = _scene_slots(win.scene)
    slot = slots.get(key)
    if slot is not None and not _slot_is_replaced_default(slot, key) and _activate_ref(win, *slot):
        if (_classic_for_brush(sculpt.brush, current=key) == key
                and not _is_replaced_default(sculpt.brush, key)):
            return
    slots.pop(key, None)

    local = _find_local_brush(key)
    if local is None:
        if not _activate_ref(win, 'ESSENTIALS', "", ESSENTIALS + ASSET_OF[key]):
            return
        src = sculpt.brush
        if not _is_essentials(src) or src.name != ASSET_OF[key] or src.sculpt_brush_type != DEFAULT_TYPE[key]:
            return
        if not _differs_from_42(src, key):
            _State.needs_local[key] = False
            return  # Blender 5.3's brush is identical to 4.2: use it as it is.
        local = _make_local_brush(key, src)
    else:
        _adopt_brush(local, key)
    _activate_ref(win, 'LOCAL', "", "Brush/" + local.name)


def _remember_slot(win, key):
    sculpt = win.scene.tool_settings.sculpt
    if _is_replaced_default(sculpt.brush, key):
        return
    # Blender may retain the old weak reference after a local asset was renamed.
    brush = sculpt.brush
    if brush is not None and brush.library is None and brush.asset_data is not None:
        _scene_slots(win.scene)[key] = ['LOCAL', "", "Brush/" + brush.name]
        return
    ref = sculpt.brush_asset_reference
    if ref is not None and ref.relative_asset_identifier:
        _scene_slots(win.scene)[key] = [ref.asset_library_type, ref.asset_library_identifier,
                                        ref.relative_asset_identifier]


# Tool slots are saved in the .blend as one hidden text property per scene.
# Blender without this add-on simply keeps it as an unused custom property.

def _load_slots():
    _State.slots.clear()
    for scene in bpy.data.scenes:
        raw = scene.get(SLOTS_PROP)
        if not isinstance(raw, str):
            continue
        try:
            data = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(data, dict):
            continue
        clean = {}
        for key, ref in data.items():
            if (key in ASSET_OF and isinstance(ref, list) and len(ref) == 3
                    and all(isinstance(x, str) for x in ref)):
                clean[key] = ref
        _State.slots[scene.session_uid] = clean


def _save_slots():
    for scene in bpy.data.scenes:
        if scene.library is not None:
            continue
        slots = _State.slots.get(scene.session_uid)
        if slots is None:
            continue
        if not slots and SLOTS_PROP not in scene:
            continue
        raw = json.dumps(slots, sort_keys=True)
        if scene.get(SLOTS_PROP) != raw:
            scene[SLOTS_PROP] = raw


def _set_tool(win, idname):
    if (_State.on and idname.startswith(PREFIX)
            and idname == PREFIX + _display_key(win.workspace, win.scene)):
        idname = "builtin.brush"
    ctx = _override(win)
    if ctx is None:
        return
    try:
        with ctx:
            bpy.ops.wm.tool_set_by_id(name=idname, space_type='VIEW_3D')
    except Exception as ex:
        print("Classic Sculpt Menu: could not set tool", idname, ex)


# -----------------------------------------------------------------------------
# Runtime toolbar and shelf presentation

def _warn_once(where, ex):
    key = (where, str(ex))
    if key not in _State.warnings:
        _State.warnings.add(key)
        print("Classic Sculpt Menu:", where, ex)


def _display_key(workspace, scene):
    # The workspace itself always keeps Blender's native brush ID. Only
    # the runtime toolbar needs to know which classic button is selected.
    key = _State.selected.get(workspace.session_uid) if workspace else None
    if key is None:
        key = _classic_key_for_scene(scene)
    return _available_key(key)


def _display_items(context, tools):
    if context is None:
        return tools
    current = PREFIX + _display_key(context.workspace, context.scene)
    return [t._replace(idname="builtin.brush") if t.idname == current else t for t in tools]


def _classic_buttons(context):
    return _display_items(context, _State.classic_tools)


def _new_buttons(context):
    return (tuple(_display_items(context, _State.new_tools)),)


def _patch_sculpt_ui():
    """Present a classic toolbar and suppress only the docked Sculpt shelf.

    Blender can write an automatic recovery snapshot without save_pre. Keep
    both the persistent tool ID and the user's shelf flag valid at all times.
    """
    from bl_ui import space_toolsystem_common as common
    from bl_ui.space_view3d import VIEW3D_AST_brush_sculpt as shelf
    if _State.sculpt_patch is not None:
        return
    original = common._activate_by_item
    prior_poll = shelf.poll
    poll_attr = vars(shelf).get("poll")

    def activate(context, space_type, item, index, *, as_fallback=False):
        patch = _State.sculpt_patch
        key = None
        if (patch and patch[0] is activate and _State.on and not as_fallback
                and space_type == 'VIEW_3D' and context.mode == 'SCULPT'
                and item.idname.startswith(PREFIX)):
            key = item.idname[len(PREFIX):]
            if key in ASSET_OF:
                # The native setup still receives our icon's keymap and options.
                item = item._replace(idname="builtin.brush")
            else:
                key = None
        result = original(context, space_type, item, index, as_fallback=as_fallback)
        if key is not None:
            _State.selected[context.workspace.session_uid] = key
        return result

    # Blender's helper stores cursor callbacks on the module-level callable.
    activate._cursor_draw_handle = original._cursor_draw_handle

    @classmethod
    def poll(cls, context):
        patch = _State.sculpt_patch
        region = getattr(context, "region", None)
        if (patch and patch[2] is poll and _State.on and region is not None
                and region.type in {'ASSET_SHELF', 'ASSET_SHELF_HEADER'}
                and _pref("hide_asset_shelf", True)):
            return False
        return prior_poll(context)

    _State.sculpt_patch = (activate, original, poll, poll_attr)
    common._activate_by_item = activate
    shelf.poll = poll


def _unpatch_sculpt_ui():
    from bl_ui import space_toolsystem_common as common
    from bl_ui.space_view3d import VIEW3D_AST_brush_sculpt as shelf
    patch, _State.sculpt_patch = _State.sculpt_patch, None
    if patch is None:
        return
    activate, original, poll, poll_attr = patch
    if common._activate_by_item is activate:
        common._activate_by_item = original
    if vars(shelf).get("poll") is poll:
        if poll_attr is None:
            del shelf.poll
        else:
            shelf.poll = poll_attr


# -----------------------------------------------------------------------------
# Keep tool and brush in sync, like the Blender 4 toolbar

def _available_key(key):
    if key in NEW_KEYS and not _pref("show_new_brushes", True):
        return "draw"
    return key


def _switch_tool(win, wkey, key, give_brush):
    if _available_key(key) != key:
        key, give_brush = "draw", True
    old = _State.last_tool.get(wkey)
    if key == "mask" and old != PREFIX + "mask":
        _State.before_mask[wkey] = old
    _State.last_tool[wkey] = PREFIX + key
    _set_tool(win, PREFIX + key)
    if give_brush:
        _activate_for_tool(win, key)


def _handle_tools(win):
    ws = win.workspace
    tool = ws.tools.from_space_view3d_mode('SCULPT', create=False)
    if tool is None:
        return
    tid = tool.idname
    wkey = ws.session_uid
    last = _State.last_tool.get(wkey)
    brush = win.scene.tool_settings.sculpt.brush

    if tid == "builtin.brush":
        key = _State.selected.get(wkey)
        if key is None:
            key = _classic_key_for_scene(win.scene)
            _State.selected[wkey] = key
            _set_tool(win, "builtin.brush")
        tid = PREFIX + key
        if _available_key(key) != key or key not in KEYS:
            _switch_tool(win, wkey, "draw", True)
            return
        if tid != last:
            # Tool clicked in the toolbar: give it its brush,
            # unless a brush of this tool is already active.
            if key == "mask" and last != PREFIX + "mask":
                _State.before_mask[wkey] = last
            _State.last_tool[wkey] = tid
            if _classic_for_brush(brush, current=key) != key or _is_replaced_default(brush, key):
                _activate_for_tool(win, key)
            return

        # Same tool: the brush changed from the header, sidebar or a shortcut.
        target = _classic_for_brush(brush, current=key)
        if target is None:
            return
        if target == key == "mask" and _is_replaced_default(brush, "mask"):
            # M pressed again on the Mask tool: back to the previous tool (4.2 toggle).
            back = _State.before_mask.get(wkey)
            if back and back.startswith(PREFIX) and back != PREFIX + "mask":
                _switch_tool(win, wkey, back[len(PREFIX):], True)
            else:
                _activate_for_tool(win, "mask")
            return
        if target != key:
            _switch_tool(win, wkey, target, _is_replaced_default(brush, target))
        elif _is_replaced_default(brush, key):
            _activate_for_tool(win, key)
        else:
            _remember_slot(win, key)

    elif tid.startswith("builtin_brush."):
        # A shortcut (V, C, G, ...) or the brush popup picked the new Brush tool.
        target = _classic_for_brush(brush)
        if (target == "mask" and last == PREFIX + "mask"
                and _is_replaced_default(brush, "mask")):
            # M pressed again while on the Mask tool: back to the previous tool (4.2 toggle).
            back = _State.before_mask.get(wkey)
            if back and back.startswith(PREFIX) and back != PREFIX + "mask":
                _switch_tool(win, wkey, back[len(PREFIX):], True)
                return
        if target is not None:
            _switch_tool(win, wkey, target, _is_replaced_default(brush, target))
        else:
            _State.last_tool[wkey] = tid
    else:
        _State.last_tool[wkey] = tid


def _tick():
    if not _State.on:
        return None
    for win in bpy.context.window_manager.windows:
        try:
            view_layer = win.view_layer
            obj = view_layer.objects.active if view_layer else None
            in_sculpt = obj is not None and obj.mode == 'SCULPT'
            if in_sculpt:
                if any(area.type == 'VIEW_3D' for area in win.screen.areas):
                    _handle_tools(win)
        except Exception as ex:
            _warn_once("window update", ex)
    try:
        _State.maintenance = (_State.maintenance + 1) % 20
        if not _State.maintenance or len(bpy.data.workspaces) != len(_State.ws_ids):
            if {ws.session_uid for ws in bpy.data.workspaces} != _State.ws_ids:
                _restore_classic_tools()
            for uid in _State.slots.keys() - {scene.session_uid for scene in bpy.data.scenes}:
                del _State.slots[uid]
    except Exception as ex:
        _warn_once("workspace update", ex)
    return 0.1


# -----------------------------------------------------------------------------
# Tool header, like Blender 4.2:
# [brush] Radius  Strength  [+ -]  Brush  Texture  Stroke  Falloff  Cursor

def _draw_classic_header(layout, context):
    from bl_ui import space_view3d as sv
    from bl_ui.space_toolsystem_common import ToolSelectPanelHelper
    ToolSelectPanelHelper.draw_active_tool_header(context, layout, tool_key=('VIEW_3D', 'SCULPT'))

    paint = context.tool_settings.sculpt
    brush = paint.brush
    # Like 4.2's brush dropdown: only the brushes of the active tool.
    preview = brush.preview.icon_id if brush and brush.preview else 0
    name = brush.name if brush else None
    if name and brush.has_unsaved_changes:
        name = "* " + name
    layout.template_asset_shelf_popover(
        VIEW3D_AST_classic_sculpt_brushes.bl_idname, name=name,
        icon='BRUSH_DATA' if not preview else 'NONE', icon_value=preview,
    )
    if brush is None:
        return

    capabilities = brush.sculpt_capabilities
    ups = paint.unified_paint_settings
    upp = sv.UnifiedPaintPanel

    if capabilities.has_color:
        row = layout.row(align=True)
        row.ui_units_x = 4
        upp.prop_unified_color(row, context, brush, "color", text="")
        upp.prop_unified_color(row, context, brush, "secondary_color", text="")
        row.separator()
        layout.prop(brush, "blend", text="", expand=False)

    size = "size"
    size_owner = ups if brush.use_unified_size else brush
    if size_owner.use_locked_size == 'SCENE':
        size = "unprojected_size"
    upp.prop_unified(
        layout, context, brush, size,
        pressure_name="use_pressure_size", unified_name="use_unified_size",
        text="Radius", slider=True, header=True,
    )
    pressure_name = "use_pressure_strength" if capabilities.has_strength_pressure else None
    upp.prop_unified(
        layout, context, brush, "strength",
        pressure_name=pressure_name, unified_name="use_unified_strength",
        text="Strength", header=True,
    )
    if capabilities.has_direction:
        layout.row().prop(brush, "direction", expand=True, text="")

    layout.popover("VIEW3D_PT_tools_brush_settings_advanced", text="Brush")
    layout.popover("VIEW3D_PT_tools_brush_texture")
    layout.popover("VIEW3D_PT_tools_brush_stroke")
    layout.popover("VIEW3D_PT_tools_brush_shape", text="Falloff")
    layout.popover("VIEW3D_PT_tools_brush_display")


def _patch_header():
    from bl_ui.space_view3d import VIEW3D_HT_tool_header
    if _State.header_patch is not None:
        return
    previous = VIEW3D_HT_tool_header.draw_tool_settings

    def draw(self, context):
        # Another add-on may retain this wrapper after we are disabled.
        active = _State.header_patch
        if active and active[0] is draw and _State.on and context.mode == 'SCULPT':
            try:
                if _active_classic_key(context) is not None:
                    _draw_classic_header(self.layout, context)
                    return
            except Exception as ex:
                _warn_once("header", ex)
        return previous(self, context)

    _State.header_patch = (draw, previous)
    VIEW3D_HT_tool_header.draw_tool_settings = draw


def _unpatch_header():
    from bl_ui.space_view3d import VIEW3D_HT_tool_header
    patch, _State.header_patch = _State.header_patch, None
    if patch and VIEW3D_HT_tool_header.draw_tool_settings is patch[0]:
        VIEW3D_HT_tool_header.draw_tool_settings = patch[1]


# -----------------------------------------------------------------------------
# On / off

def enable():
    if _State.on or bpy.app.background:
        return
    if not _State.slots:
        _load_slots()
    tools = _tools_list()
    _State.original = list(tools)
    try:
        _State.classic_tools = _make_tooldefs()
        classic = _build_classic(_State.original, _pref("keep_new_tools", False))
        _patch_sculpt_ui()
        _patch_header()
        _hook_sidebar(True)
        tools[:] = classic
        _State.on = True
        _State.last_tool.clear()
        _restore_classic_tools()
        if not bpy.app.timers.is_registered(_tick):
            bpy.app.timers.register(_tick, first_interval=0.05, persistent=True)
        _redraw()
    except Exception:
        if _State.on:
            disable()
        else:
            _unpatch_sculpt_ui()
            _unpatch_header()
            _hook_sidebar(False)
            _remove_keymaps()
            _State.classic_tools = None
        raise


def _extra_tools(tools):
    known = {PREFIX + k for k in KEYS}
    for item in _State.original:
        known.update(_item_ids(item))
    return [i for i in tools if _item_ids(i) and _item_ids(i).isdisjoint(known)]


def disable():
    if not _State.on:
        return
    tools = _tools_list()
    tools[:] = _State.original + _extra_tools(tools)
    _State.on = False
    _unpatch_sculpt_ui()
    _unpatch_header()
    _hook_sidebar(False)
    if bpy.app.timers.is_registered(_tick):
        bpy.app.timers.unregister(_tick)

    # Re-bind the default Brush keymap on active sculpt viewports.
    for win in bpy.context.window_manager.windows:
        obj = win.view_layer.objects.active if win.view_layer else None
        if obj and obj.mode == 'SCULPT':
            tool = win.workspace.tools.from_space_view3d_mode('SCULPT', create=False)
            if tool is not None and tool.idname == "builtin.brush":
                _set_tool(win, "builtin.brush")
    _State.selected.clear()
    _State.last_tool.clear()
    _State.before_mask.clear()
    _remove_keymaps()
    _State.classic_tools = None
    _State.new_tools = []
    _redraw()


def _rebuild(_self=None, _context=None):
    if _State.on:
        tools = _tools_list()
        extras = _extra_tools(tools)
        tools[:] = _build_classic(_State.original, _pref("keep_new_tools", False)) + extras
        if not _pref("show_new_brushes", True):
            for win in bpy.context.window_manager.windows:
                obj = win.view_layer.objects.active if win.view_layer else None
                tool = win.workspace.tools.from_space_view3d_mode('SCULPT', create=False)
                uid = win.workspace.session_uid
                if (obj and obj.mode == 'SCULPT' and tool and tool.idname == 'builtin.brush'
                        and _State.selected.get(uid) in NEW_KEYS and _override(win) is not None):
                    _State.selected[uid] = "draw"
                    _switch_tool(win, uid, "draw", True)
            for uid, key in _State.selected.items():
                if key in NEW_KEYS:
                    _State.selected[uid] = "draw"
        _redraw()


def _shelf_pref_changed(self, _context):
    if _State.on:
        _redraw()


# -----------------------------------------------------------------------------
# Brush selector like Blender 4.2: only the brushes that belong to the active tool
# (Blender 5.3 defaults that were remade as 4.2 brushes are left out).

def _brush_type_identifier(value):
    for item in bpy.types.Brush.bl_rna.properties['sculpt_brush_type'].enum_items:
        if item.value == value:
            return item.identifier
    return None


def _active_classic_key(context):
    ws = context.workspace
    tool = ws.tools.from_space_view3d_mode('SCULPT', create=False) if ws else None
    if _State.on and tool is not None and tool.idname == "builtin.brush":
        return _display_key(ws, context.scene)
    return None


def _asset_classic_key(asset, current):
    local = asset.local_id
    if local is not None:
        if not getattr(local, "use_paint_sculpt", False):
            return None
        return _classic_for_brush(local, current)
    meta = asset.metadata
    if not meta.get("use_paint_sculpt", False):
        return None
    key = KEY_OF_ASSET.get(asset.name)
    if key and asset.owner_asset_library.type == 'ESSENTIALS':
        if _State.needs_local.get(key, key in KNOWN_REMADE):
            return None
        return key
    btype = meta.get("sculpt_brush_type")
    if btype is None:
        return None
    return _key_for_type(_brush_type_identifier(btype), asset.name, current)


class VIEW3D_AST_classic_sculpt_brushes(BrushAssetShelf, bpy.types.AssetShelf):
    bl_idname = "VIEW3D_AST_classic_sculpt_brushes"
    bl_space_type = 'VIEW_3D'
    bl_options = {'NO_ASSET_DRAG', 'ACTIVATE_FOR_CONTEXT_MENU'}
    mode = 'SCULPT'
    mode_prop = "use_paint_sculpt"
    brush_type_prop = "sculpt_brush_type"

    @classmethod
    def poll(cls, context):
        if not _State.on:
            return False
        region = context.region
        if region is not None and region.type in {'ASSET_SHELF', 'ASSET_SHELF_HEADER'}:
            return False
        ob = getattr(context, "object", None)
        return ob is not None and ob.mode == 'SCULPT'

    @classmethod
    def asset_poll(cls, asset):
        if asset.id_type != 'BRUSH':
            return False
        try:
            current = _active_classic_key(bpy.context)
            key = _asset_classic_key(asset, current)
            if key is None:
                return False
            return current is None or key == current
        except Exception:
            return False


# -----------------------------------------------------------------------------
# New brushes: Blender 4.2 way (copy in this file) or Blender 5 way (asset library)

class CLASSIC_SCULPT_OT_new_brush(bpy.types.Operator):
    bl_idname = "classic_sculpt.new_brush"
    bl_label = "New Brush"
    bl_description = ("Make a copy of the active brush to change it. "
                      "Stored in this file (Blender 4.2 way) or in an asset library (Blender 5 way), "
                      "see Classic Sculpt in the sidebar")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'SCULPT' and context.tool_settings.sculpt.brush is not None

    def invoke(self, context, event):
        if _pref("new_brush_target", 'FILE') == 'LIBRARY':
            return bpy.ops.brush.asset_save_as('INVOKE_DEFAULT')
        return self.execute(context)

    def execute(self, context):
        src = context.tool_settings.sculpt.brush
        key = _classic_for_brush(src, _active_classic_key(context))
        brush = src.copy()
        if CLASSIC_TAG in brush:
            del brush[CLASSIC_TAG]
        if key is not None:
            brush[USER_TOOL] = key
        try:
            if brush.asset_data is None:
                brush.asset_mark()
            brush.asset_data.description = "Custom brush"
        except Exception as ex:
            print("Classic Sculpt Menu: could not mark brush as asset", ex)
        brush.use_fake_user = True
        result = bpy.ops.brush.asset_activate(
            asset_library_type='LOCAL', relative_asset_identifier="Brush/" + brush.name)
        if 'FINISHED' not in result:
            self.report({'WARNING'}, "Made {:s}, but could not select it".format(brush.name))
        else:
            if key is not None and _State.on:
                _remember_slot(context.window, key)
            self.report({'INFO'}, "New brush: {:s} (stored in this file)".format(brush.name))
        return {'FINISHED'}


def _old_brushes():
    """Sculpt brushes from older .blend files (Blender 4.2 and before): local, not assets,
    so Blender 5 does not show them anywhere."""
    return [b for b in bpy.data.brushes
            if b.library is None and b.asset_data is None
            and getattr(b, "use_paint_sculpt", False) and CLASSIC_TAG not in b
            and not any(_is_old_42_brush(b, key) for key in NAME_42)]  # used by their tool


def _preview_from_texture(brush, size=128):
    """Old brushes have no preview in Blender 5: show their texture instead."""
    tex = brush.texture
    img = getattr(tex, "image", None) if tex else None
    if img is None or img.size[0] == 0 or img.size[1] == 0:
        return False
    import numpy as np
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    small = px[(np.arange(size) * h // size)][:, (np.arange(size) * w // size)].copy()
    small[..., 3] = 1.0
    preview = brush.preview_ensure()
    preview.image_size = (size, size)
    preview.image_pixels_float.foreach_set(small.ravel())
    return True


# Rendered in Blender from the editable meshes defined in source/build_previews.py.
# Match local sculpt assets by BOTH name and actual type. The older Human Base
# Meshes file contains a brush called "Scene Project" that opens as BLUR.
_PREVIEW_ART = {
    ("Crayon", "PAINT"): "crayon",
    ("Paint Roller", "PAINT"): "paint_roller",
    ("Wet Paint", "PAINT"): "wet_paint",
    ("Spray", "PAINT"): "spray",
    ("Grab 2D", "GRAB"): "grab_2d",
    ("Surface Smooth", "SMOOTH"): "surface_smooth",
    ("Scene Project", "BLUR"): "scene_project",
}


def _missing_art(brush):
    if (brush.library is not None or not brush.is_editable or brush.asset_data is None
            or not brush.use_paint_sculpt or CLASSIC_TAG in brush or USER_TOOL in brush):
        return None
    art = _PREVIEW_ART.get((brush.name, brush.sculpt_brush_type))
    if not art or brush.texture is not None or brush.mask_texture is not None:
        return None
    preview = brush.preview
    if preview and (preview.is_image_custom or preview.is_icon_custom or preview.image_size[0] > 0):
        return None
    return art


def _add_preview_art(brush):
    slug = _missing_art(brush)
    if slug is None:
        return False
    path = os.path.join(os.path.dirname(__file__), "previews", slug + ".png")
    with bpy.context.temp_override(id=brush):
        result = bpy.ops.ed.lib_id_load_custom_preview(filepath=path)
    if 'FINISHED' not in result or not brush.preview or not brush.preview.image_size[0]:
        raise RuntimeError("Blender could not load " + slug + ".png")
    return True


class CLASSIC_SCULPT_OT_add_previews(bpy.types.Operator):
    bl_idname = "classic_sculpt.add_previews"
    bl_label = "Add Missing Previews"
    bl_description = ("Add Classic icons to recognized local brush assets without a preview. "
                      "Existing previews and brush settings are preserved")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return _State.on and context.mode == 'SCULPT'

    def execute(self, context):
        count = errors = 0
        for brush in list(bpy.data.brushes):
            try:
                if _add_preview_art(brush):
                    count += 1
            except Exception as ex:
                errors += 1
                self.report({'WARNING'}, "Preview for {}: {}".format(brush.name, ex))
        _redraw()
        self.report({'INFO'}, "Added {} brush preview(s)".format(count))
        return {'CANCELLED'} if errors and not count else {'FINISHED'}


class CLASSIC_SCULPT_OT_use_old_brushes(bpy.types.Operator):
    bl_idname = "classic_sculpt.use_old_brushes"
    bl_label = "Make Old Brushes Usable"
    bl_description = ("Brushes from older Blender files are hidden in Blender 5. "
                      "Mark them as assets of this file, so they appear under their tool again")
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        count = 0
        for brush in _old_brushes():
            try:
                brush.asset_mark()
                brush.use_fake_user = True
                count += 1
            except Exception as ex:
                print("Classic Sculpt Menu: could not mark", brush.name, ex)
                continue
            try:
                preview = brush.preview
                if preview and (preview.is_image_custom or preview.is_icon_custom or preview.image_size[0] > 0):
                    continue
                if not _preview_from_texture(brush):
                    _add_preview_art(brush)
            except Exception as ex:
                self.report({'WARNING'}, "Preview for {}: {}".format(brush.name, ex))
        _redraw()
        self.report({'INFO'}, "{:d} old brush(es) can be used again".format(count))
        return {'FINISHED'}


def _draw_brush_select_extra(self, context):
    # 4.2 had the "new brush" button in the sidebar's Brushes panel.
    if _State.on and context.mode == 'SCULPT':
        self.layout.operator(CLASSIC_SCULPT_OT_new_brush.bl_idname, text="New Brush", icon='ADD')


def _hook_sidebar(on):
    panel = getattr(bpy.types, "VIEW3D_PT_tools_brush_select", None)
    if panel is None:
        return
    try:
        panel.remove(_draw_brush_select_extra)
    except Exception:
        pass
    if on:
        panel.append(_draw_brush_select_extra)


# -----------------------------------------------------------------------------
# UI

class ClassicSculptPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    classic_on: BoolProperty(
        name="Classic Look",
        description="Classic look is on (remembered between sessions)",
        default=False,
    )
    hide_asset_shelf: BoolProperty(
        name="Hide Asset Shelf",
        description="Hide the brush asset shelf in Sculpt Mode while the classic look is on",
        default=True,
        update=_shelf_pref_changed,
    )
    new_brush_target: EnumProperty(
        name="New Brushes",
        description="Where New Brush stores the copy",
        items=[
            ('FILE', "This File", "Store new brushes in the .blend file, like Blender 4.2"),
            ('LIBRARY', "Asset Library", "Save new brushes as assets in a library, like Blender 5"),
        ],
        default='FILE',
    )
    show_new_brushes: BoolProperty(
        name="Show New Blender 5 Brushes",
        description="Extra group at the bottom of the toolbar for brush types that did not exist in Blender 4.2",
        default=True,
        update=_rebuild,
    )
    keep_new_tools: BoolProperty(
        name="Keep Add Primitive Tools",
        description="Keep the Add Primitive tools from Blender 5 in the classic toolbar",
        default=False,
        update=_rebuild,
    )

    def draw(self, _context):
        col = self.layout.column()
        col.prop(self, "hide_asset_shelf")
        col.prop(self, "keep_new_tools")
        col.prop(self, "show_new_brushes")
        col.prop(self, "new_brush_target")


class CLASSIC_SCULPT_OT_toggle(bpy.types.Operator):
    bl_idname = "classic_sculpt.toggle"
    bl_label = "Toggle Classic Look"
    bl_description = "Switch between the classic Blender 4 sculpt toolbar and the Blender 5 layout"
    bl_options = {'REGISTER'}

    def execute(self, context):
        prefs = _prefs()
        if _State.on:
            disable()
        else:
            enable()
        if prefs is not None:
            prefs.classic_on = _State.on
            context.preferences.is_dirty = True
        return {'FINISHED'}


def _set_shelf(context, area, visible):
    # RNA is read-only while Classic suppresses the docked shelf. Blender's
    # native region operator can still toggle its stored visibility flag.
    space = area.spaces.active
    if space.show_region_asset_shelf == visible:
        return
    region = next((r for r in area.regions if r.type == 'WINDOW'), None)
    if region is None:
        raise RuntimeError("The 3D Viewport is not ready")
    with context.temp_override(area=area, region=region):
        bpy.ops.screen.region_toggle(region_type='ASSET_SHELF')
    if space.show_region_asset_shelf != visible:
        raise RuntimeError("Blender could not change Asset Shelf visibility")
    area.tag_redraw()


def _sculpt_view(context):
    return context.mode == 'SCULPT' and context.area and context.area.type == 'VIEW_3D'


class CLASSIC_SCULPT_OT_restore_shelf(bpy.types.Operator):
    bl_idname = "classic_sculpt.restore_shelf"
    bl_label = "Restore Blender Asset Shelf"
    bl_description = (
        "Show Blender's brush shelf in this viewport. With Classic on, also turn off "
        "Hide Asset Shelf for all projects. Save the file to keep this viewport setting"
    )

    @classmethod
    def poll(cls, context):
        return bool(_sculpt_view(context))

    def execute(self, context):
        try:
            _set_shelf(context, context.area, True)
            _fix_workspace_tool(context.workspace)
        except (RuntimeError, AttributeError) as ex:
            self.report({'ERROR'}, str(ex))
            return {'CANCELLED'}
        prefs = _prefs()
        if _State.on and prefs is not None and prefs.hide_asset_shelf:
            prefs.hide_asset_shelf = False
            context.preferences.is_dirty = True
        _redraw()
        self.report({'INFO'}, "Asset Shelf restored. Save to keep the viewport setting")
        return {'FINISHED'}


class CLASSIC_SCULPT_OT_save_share(bpy.types.Operator):
    bl_idname = "classic_sculpt.save_share"
    bl_label = "Save Copy for Sharing"
    bl_description = (
        "Save a new .blend with the Asset Shelf enabled in this layout for people without "
        "Classic. Keeps your current file and view open. Requires Load UI on their end. "
        "External files are not packed"
    )

    filepath: StringProperty(name="File Path", subtype='FILE_PATH', options={'SKIP_SAVE'})
    filter_glob: StringProperty(default="*.blend", options={'HIDDEN'})
    check_existing: BoolProperty(default=True, options={'HIDDEN'})

    @classmethod
    def poll(cls, context):
        return bool(_sculpt_view(context))

    def invoke(self, context, _event):
        stem = os.path.splitext(bpy.data.filepath)[0] or os.path.join(
            os.path.expanduser("~"), "Untitled")
        self.filepath = stem + "-shared.blend"
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    def check(self, _context):
        if not self.filepath or not os.path.basename(self.filepath):
            return False
        path = bpy.path.ensure_ext(self.filepath, ".blend")
        if path == self.filepath:
            return False
        self.filepath = path
        return True

    def execute(self, context):
        if not _sculpt_view(context):
            self.report({'ERROR'}, "Return to a Sculpt Mode viewport to save a copy")
            return {'CANCELLED'}
        if not self.filepath or not os.path.basename(self.filepath):
            self.report({'ERROR'}, "Choose a new file name")
            return {'CANCELLED'}
        path = bpy.path.ensure_ext(bpy.path.abspath(self.filepath), ".blend")
        if not os.path.isabs(path) or not os.path.isdir(os.path.dirname(path)):
            self.report({'ERROR'}, "Choose an existing folder for the copy")
            return {'CANCELLED'}
        if (os.path.lexists(path) or (bpy.data.filepath and
                os.path.normcase(os.path.realpath(path)) ==
                os.path.normcase(os.path.realpath(bpy.data.filepath)))):
            self.report({'ERROR'}, "Choose a new name. Sharing never replaces an existing file")
            return {'CANCELLED'}

        changed = []
        problems = []
        try:
            for area in context.screen.areas:
                if area.type == 'VIEW_3D' and not area.spaces.active.show_region_asset_shelf:
                    changed.append(area)
                    _set_shelf(context, area, True)
            _restore_classic_tools()
            result = bpy.ops.wm.save_as_mainfile(
                'EXEC_DEFAULT', filepath=path, copy=True, relative_remap=True)
            if 'FINISHED' not in result:
                self.report({'ERROR'}, "Blender did not save the copy")
                return {'CANCELLED'}
        except (RuntimeError, OSError, AttributeError, ValueError) as ex:
            self.report({'ERROR'}, "Could not save copy. " + str(ex))
            return {'CANCELLED'}
        finally:
            for area in reversed(changed):
                try:
                    _set_shelf(context, area, False)
                except (RuntimeError, AttributeError, ReferenceError) as ex:
                    problems.append(str(ex))
            if problems:
                self.report({'WARNING'}, "Check your viewport. " + problems[0])
        self.report({'INFO'}, "Saved copy " + os.path.basename(path))
        return {'FINISHED'}


class VIEW3D_PT_classic_sculpt_menu(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Classic Sculpt"
    bl_label = "Classic Sculpt Menu"

    def draw(self, context):
        layout = self.layout
        if context.mode != 'SCULPT':
            layout.label(text="Works in Sculpt Mode", icon='INFO')
        col = layout.column()
        col.scale_y = 1.6
        if _State.on:
            col.operator(CLASSIC_SCULPT_OT_toggle.bl_idname,
                         text="Turn Classic Look Off", icon='LOOP_BACK', depress=True)
        else:
            col.operator(CLASSIC_SCULPT_OT_toggle.bl_idname,
                         text="Turn Classic Look On", icon='SCULPTMODE_HLT')
        prefs = _prefs()
        if prefs is not None:
            sub = layout.column(align=True)
            sub.prop(prefs, "hide_asset_shelf")
            sub.prop(prefs, "keep_new_tools")
            sub.prop(prefs, "show_new_brushes")

        if _State.on and context.mode == 'SCULPT':
            box = layout.box()
            box.label(text="Brushes", icon='BRUSH_DATA')
            box.operator(CLASSIC_SCULPT_OT_new_brush.bl_idname, text="New Brush", icon='ADD')
            if prefs is not None:
                box.label(text="New brushes go to:")
                box.row().prop(prefs, "new_brush_target", expand=True)
            old = len(_old_brushes())
            if old:
                box.label(text="{:d} old brush(es) in this file".format(old), icon='INFO')
                box.operator(CLASSIC_SCULPT_OT_use_old_brushes.bl_idname, icon='ASSET_MANAGER')
            missing = sum(1 for b in bpy.data.brushes if _missing_art(b))
            if missing:
                box.operator(CLASSIC_SCULPT_OT_add_previews.bl_idname,
                             text="Add Missing Previews ({})".format(missing), icon='IMAGE_DATA')

        if context.mode == 'SCULPT':
            box = layout.box()
            box.label(text="Sharing and Recovery")
            col = box.column(align=True)
            col.scale_y = 1.2
            col.operator(CLASSIC_SCULPT_OT_save_share.bl_idname, icon='FILE_TICK')
            col.operator(CLASSIC_SCULPT_OT_restore_shelf.bl_idname, icon='LOOP_BACK')


# -----------------------------------------------------------------------------
# Registration

@persistent
def _on_load_post(_dummy):
    _State.selected.clear()
    _State.last_tool.clear()
    _State.before_mask.clear()
    _State.needs_local.clear()
    _State.warnings.clear()
    _load_slots()
    if _State.on:
        _restore_classic_tools()


def _classic_key_for_scene(scene):
    sculpt = scene.tool_settings.sculpt if scene else None
    brush = sculpt.brush if sculpt else None
    key = None
    if brush is not None:
        try:
            key = _classic_for_brush(brush)
        except Exception:
            key = None
    if key not in KEYS or (key in NEW_KEYS and not _pref("show_new_brushes", True)):
        key = "draw"
    return key


def _fix_workspace_tool(ws):
    """Repair references from recovery files created before 1.4.5."""
    tool = ws.tools.from_space_view3d_mode('SCULPT', create=False)
    if tool is not None and tool.idname.startswith(PREFIX):
        tool.idname = "builtin.brush"


def _restore_classic_tools():
    for ws in bpy.data.workspaces:
        if ws.library is None:
            _fix_workspace_tool(ws)
    _State.ws_ids = {ws.session_uid for ws in bpy.data.workspaces}
    for cache in (_State.last_tool, _State.before_mask, _State.selected):
        for uid in cache.keys() - _State.ws_ids:
            del cache[uid]


@persistent
def _on_save_pre(_dummy):
    try:
        _save_slots()
    except Exception as ex:
        print("Classic Sculpt Menu: could not store tool brushes", ex)


def _enable_on_startup():
    try:
        if not bpy.app.background and _pref("classic_on", False):
            enable()
    except Exception as ex:
        print("Classic Sculpt Menu: could not turn on classic look", ex)
    return None


classes = (
    VIEW3D_AST_classic_sculpt_brushes,
    CLASSIC_SCULPT_OT_new_brush,
    CLASSIC_SCULPT_OT_use_old_brushes,
    CLASSIC_SCULPT_OT_add_previews,
    ClassicSculptPreferences,
    CLASSIC_SCULPT_OT_toggle,
    CLASSIC_SCULPT_OT_save_share,
    CLASSIC_SCULPT_OT_restore_shelf,
    VIEW3D_PT_classic_sculpt_menu,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.app.handlers.load_post.append(_on_load_post)
    bpy.app.handlers.save_pre.append(_on_save_pre)
    if not bpy.app.background:
        bpy.app.timers.register(_enable_on_startup, first_interval=0.2, persistent=True)


def unregister():
    disable()
    _remove_keymaps()
    _State.classic_tools = None
    if bpy.app.timers.is_registered(_enable_on_startup):
        bpy.app.timers.unregister(_enable_on_startup)
    if _on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_on_load_post)
    if _on_save_pre in bpy.app.handlers.save_pre:
        bpy.app.handlers.save_pre.remove(_on_save_pre)
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
