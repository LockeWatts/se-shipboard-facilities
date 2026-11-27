"""Runs the mod's settings and data-final-fixes stages against mock prototypes.

The mod calls Space Exploration's data_util to rebuild tooltips. Given an unpacked
copy of Space Exploration, the test loads the real one from it. Without one, as in
CI, it uses a stand-in below that follows the same rules.

Usage: python3 dev/mock_test.py [unpacked space-exploration directory]
Needs the lupa package (pip install lupa).
"""
import os
import sys

import lupa

SE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
MOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
print("tooltip code: " + ("Space Exploration's own, from " + SE if SE else "built-in stand-in"))

L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.globals().SE_DIR = SE
L.globals().MOD_DIR = MOD
L.execute(r'''
package.path = MOD_DIR .. "/?.lua;" .. package.path
if SE_DIR then
  -- Factorio resolves "__mod-name__.path" to that mod's files.
  table.insert(package.searchers or package.loaders, 2, function(name)
    local rest = name:match("^__space%-exploration__[./](.+)$")
    if not rest then return nil end
    local path = SE_DIR .. "/" .. rest:gsub("%.lua$", ""):gsub("%.", "/") .. ".lua"
    local chunk, err = loadfile(path)
    if not chunk then return "\n\t" .. tostring(err) end
    return chunk
  end)
else
  -- Stand-in for the two data_util functions the mod uses. Like Space Exploration's,
  -- it lists land for the ground layer, space platform for the space layer and
  -- spaceship for either the space or the spaceship layer, and replaces the
  -- tooltip line that has the same key.
  package.preload["__space-exploration__.data_util"] = function()
    local data_util = {}
    function data_util.collision_description_sub(prototype, collision_mask)
      if not collision_mask then return end
      local places = {}
      if collision_mask.layers["ground_tile"] then table.insert(places, "space-exploration.collision_mask_land") end
      if collision_mask.layers["space_tile"] then table.insert(places, "space-exploration.collision_mask_space_platform") end
      if collision_mask.layers["moving_tile"] or collision_mask.layers["space_tile"] then
        table.insert(places, "space-exploration.collision_mask_spaceship")
      end
      if #places == 0 then return end
      local field = { key = "cannot-be-placed-on", name = "", order = 0,
        value = { "space-exploration.cannot_be_placed_on_line", places } }
      prototype.custom_tooltip_fields = prototype.custom_tooltip_fields or {}
      for i, existing in ipairs(prototype.custom_tooltip_fields) do
        if existing.key == field.key then prototype.custom_tooltip_fields[i] = field return end
      end
      table.insert(prototype.custom_tooltip_fields, field)
    end
    function data_util.collision_description(prototype)
      if not prototype.collision_mask then return end
      data_util.collision_description_sub(prototype, prototype.collision_mask)
    end
    return data_util
  end
end

function table.deepcopy(o)
  if type(o) ~= "table" then return o end
  local c = {} for k, v in pairs(o) do c[k] = table.deepcopy(v) end return c
end
function log() end
defines = setmetatable({}, { __index = function(t, k) local v = setmetatable({}, getmetatable(t)) rawset(t, k, v) return v end })
mods = { ["space-exploration"] = "0.7.64" }
package.preload["util"] = function() return {} end

space_collision_layer = "space_tile"
spaceship_collision_layer = "moving_tile"

data = { raw = {} }
setmetatable(data.raw, { __index = function(t, k) local v = {} rawset(t, k, v) return v end })
function data:extend(list)
  for _, p in ipairs(list) do
    assert(p.type and p.name, "prototype needs type and name")
    assert(not rawget(data.raw[p.type], p.name), "duplicate " .. p.name)
    data.raw[p.type][p.name] = p
  end
end

local function mask(extra)
  local layers = { item = true, object = true, player = true, water_tile = true, ground_tile = true }
  for k, v in pairs(extra or {}) do layers[k] = v end
  return { layers = layers }
end
local function machine(name, categories, extra_layers)
  data.raw["assembling-machine"][name] = { type = "assembling-machine", name = name,
    crafting_categories = categories, collision_mask = mask(extra_layers),
    custom_tooltip_fields = { { key = "cannot-be-placed-on", value = "stale" } } }
  data.raw.item[name] = { type = "item", name = name, place_result = name,
    custom_tooltip_fields = { { key = "cannot-be-placed-on", value = "stale" } } }
end
local banned = { moving_tile = true }
machine("se-space-material-fabricator", { "space-materialisation" }, banned)
machine("se-space-particle-collider", { "space-collider" }, banned)
machine("se-space-plasma-generator", { "space-plasma" }, banned)
machine("se-space-growth-facility", { "space-growth" }, banned)
machine("se-space-genetics-laboratory", { "space-genetics" }, banned)
machine("se-space-astrometrics-laboratory", { "space-astrometrics" }, banned)
machine("se-space-gravimetrics-laboratory", { "space-gravimetrics", "arcosphere" }, banned)
machine("se-space-electromagnetics-laboratory", { "space-electromagnetics", "crafting-or-electromagnetics" }, banned)
for _, n in ipairs({ "", "-xray", "-gammaray", "-microwave", "-radio" }) do
  machine("se-space-telescope" .. n, { "space-observation" .. n }, banned)
end
-- Buildings the mod leaves alone.
machine("assembling-machine-3", { "crafting", "crafting-or-electromagnetics" })
machine("se-space-particle-accelerator", { "space-accelerator" })
machine("se-dimensional-anchor", { "dimensional-anchor" }, banned)
-- A space building with Space Exploration's grounded copy, as phase 3 leaves it.
machine("se-space-assembling-machine", { "crafting", "space-crafting" })
data.raw["assembling-machine"]["se-space-assembling-machine"].crafting_speed = 1.25
data.raw["assembling-machine"]["se-space-assembling-machine"].localised_name = { "entity-name.se-space-assembling-machine" }
data.raw["assembling-machine"]["se-space-assembling-machine-grounded"] = { type = "assembling-machine",
  name = "se-space-assembling-machine-grounded", crafting_categories = { "crafting" }, crafting_speed = 1.25, hidden = true,
  placeable_by = { item = "se-space-assembling-machine", count = 1 },
  localised_name = { "space-exploration.structure_name_grounded", { "entity-name.se-space-assembling-machine" } },
  collision_mask = mask() }

-- Effects as Space Exploration defines them: space buildings take everything but
-- productivity, and the fuel refinery takes everything but loses productivity in
-- its "-spaced" copy.
local no_productivity = { "consumption", "speed", "pollution", "quality" }
for _, name in ipairs({ "se-space-manufactory", "se-space-biochemical-laboratory", "se-space-thermodynamics-laboratory",
    "se-space-radiation-laboratory", "se-space-mechanical-laboratory", "se-space-supercomputer-1" }) do
  machine(name, { "crafting" })
end
for _, name in ipairs({ "se-space-assembling-machine", "se-space-assembling-machine-grounded", "se-space-manufactory",
    "se-space-biochemical-laboratory", "se-space-thermodynamics-laboratory", "se-space-radiation-laboratory",
    "se-space-mechanical-laboratory", "se-space-electromagnetics-laboratory", "se-space-supercomputer-1",
    "se-space-material-fabricator", "se-space-telescope" }) do
  data.raw["assembling-machine"][name].allowed_effects = table.deepcopy(no_productivity)
end
machine("se-fuel-refinery", { "fuel-refining" })
data.raw["assembling-machine"]["se-fuel-refinery"].allowed_effects = { "consumption", "speed", "productivity", "pollution", "quality" }
data.raw["assembling-machine"]["se-fuel-refinery-spaced"] = { type = "assembling-machine", name = "se-fuel-refinery-spaced",
  crafting_categories = { "fuel-refining" }, allowed_effects = table.deepcopy(no_productivity), hidden = true, collision_mask = mask() }
-- A "-spaced" copy whose original never allowed productivity stays as it is.
machine("some-mod-machine", { "crafting" })
data.raw["assembling-machine"]["some-mod-machine"].allowed_effects = { "speed" }
data.raw["assembling-machine"]["some-mod-machine-spaced"] = { type = "assembling-machine", name = "some-mod-machine-spaced",
  crafting_categories = { "crafting" }, allowed_effects = { "speed" }, hidden = true, collision_mask = mask() }

data.raw.lab["lab"] = { type = "lab", name = "lab", inputs = { "automation-science-pack", "logistic-science-pack" },
  collision_mask = mask({ space_tile = true }) }
data.raw.lab["se-space-science-lab"] = { type = "lab", name = "se-space-science-lab",
  inputs = { "automation-science-pack", "logistic-science-pack", "se-rocket-science-pack", "se-astronomic-science-pack-1" },
  collision_mask = mask(banned), custom_tooltip_fields = { { key = "cannot-be-placed-on", value = "stale" } } }
data.raw["ammo-turret"]["se-meteor-defence-container"] = { type = "ammo-turret", name = "se-meteor-defence-container",
  collision_mask = mask(banned) }
data.raw.item["se-meteor-defence"] = { type = "item", name = "se-meteor-defence", place_result = "se-meteor-defence-container" }
data.raw.item["se-space-science-lab"] = { type = "item", name = "se-space-science-lab", place_result = "se-space-science-lab" }
''')

L.execute('dofile(MOD_DIR .. "/settings.lua")')


def run(overrides=None):
    """Runs data-final-fixes on a fresh copy of the prototypes, with some settings changed from their defaults."""
    L.globals().OVERRIDES = L.table_from(overrides or {})
    L.execute(r'''
      settings = { startup = {} }
      for name, setting in pairs(data.raw["bool-setting"]) do
        local value = OVERRIDES[name]
        if value == nil then value = setting.default_value end
        settings.startup[name] = { value = value }
      end
      original_raw = original_raw or table.deepcopy(data.raw)
      for k in pairs(data.raw) do data.raw[k] = nil end
      for k, v in pairs(table.deepcopy(original_raw)) do data.raw[k] = v end
      for _, name in ipairs({ "shared", "__space-exploration__.data_util", "__space-exploration__.shared_util",
          "__space-exploration__.scripts.log" }) do package.loaded[name] = nil end
      dofile(MOD_DIR .. "/data-final-fixes.lua")
    ''')


def ser(v):
    return L.eval(r'''function(v)
      local function ser(v)
        if type(v) ~= "table" then return tostring(v) end
        local keys = {} for k in pairs(v) do keys[#keys + 1] = k end
        table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
        local parts = {}
        for _, k in ipairs(keys) do parts[#parts + 1] = (type(k) == "number" and "" or (tostring(k) .. "=")) .. ser(v[k]) end
        return "{" .. table.concat(parts, ", ") .. "}"
      end
      return ser(v) end''')(v)


failures = []


def check(label, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + label + (f"  ({detail})" if detail and not ok else ""))
    if not ok:
        failures.append(label)


raw = L.globals().data.raw
unbanned = ["se-space-material-fabricator", "se-space-particle-collider", "se-space-plasma-generator",
            "se-space-growth-facility", "se-space-genetics-laboratory", "se-space-astrometrics-laboratory",
            "se-space-gravimetrics-laboratory", "se-space-electromagnetics-laboratory", "se-space-telescope",
            "se-space-telescope-xray", "se-space-telescope-gammaray", "se-space-telescope-microwave",
            "se-space-telescope-radio"]

settings = raw["bool-setting"]
check("thirteen startup settings", len(list(settings.keys())) == 13)
check("meteor defence setting off by default", settings["sesf-allow-meteor-defence"].default_value is False)
check("every other setting on by default",
      all(x.default_value for n, x in settings.items() if n != "sesf-allow-meteor-defence"))

run()
am = raw["assembling-machine"]
for name in unbanned:
    check(f"{name} allowed on ships", not am[name].collision_mask.layers["moving_tile"])
    check(f"{name} gets no grounded copy", am[name + "-grounded"] is None)
lab = raw.lab["se-space-science-lab"]
check("space science lab allowed on ships", not lab.collision_mask.layers["moving_tile"])
check("space science lab gets no grounded copy", raw.lab["se-space-science-lab-grounded"] is None)
check("meteor defence banned by default",
      bool(raw["ammo-turret"]["se-meteor-defence-container"].collision_mask.layers["moving_tile"]))
check("dimensional anchor still banned", bool(am["se-dimensional-anchor"].collision_mask.layers["moving_tile"]))

tip = ser(am["se-space-material-fabricator"].custom_tooltip_fields)
check("fabricator tooltip no longer lists spaceships", "collision_mask_spaceship" not in tip and "stale" not in tip, tip)
check("fabricator tooltip still lists land", "collision_mask_land" in tip, tip)
item_tip = ser(raw.item["se-space-material-fabricator"].custom_tooltip_fields)
check("fabricator item tooltip updated too", "collision_mask_spaceship" not in item_tip and "stale" not in item_tip, item_tip)
anchor_tip = ser(am["se-dimensional-anchor"].custom_tooltip_fields)
check("untouched building keeps its tooltip", "stale" in anchor_tip, anchor_tip)

g = am["se-space-assembling-machine-grounded"]
check("grounded space assembler keeps space recipes", ser(g.crafting_categories) == "{crafting, space-crafting}",
      ser(g.crafting_categories))
check("grounded space assembler keeps its name, hidden and placed by the same item",
      ser(g.localised_name) == "{entity-name.se-space-assembling-machine}" and g.hidden
      and g.placeable_by.item == "se-space-assembling-machine" and g.name == "se-space-assembling-machine-grounded",
      ser(g.localised_name))
check("original space assembler unchanged", ser(am["se-space-assembling-machine"].crafting_categories) == "{crafting, space-crafting}")

def prod(name):
    effects = raw["assembling-machine"][name].allowed_effects
    return effects is not None and "productivity" in list(effects.values())


for name in ["se-space-assembling-machine", "se-space-manufactory", "se-space-biochemical-laboratory",
             "se-space-thermodynamics-laboratory", "se-space-radiation-laboratory", "se-space-mechanical-laboratory",
             "se-space-electromagnetics-laboratory"]:
    check(f"{name} takes productivity", prod(name))
check("grounded space assembler takes productivity too", prod("se-space-assembling-machine-grounded"))
check("fuel refinery keeps productivity in space", prod("se-fuel-refinery-spaced"))
check("fuel refinery itself unchanged", prod("se-fuel-refinery"))
for name in ["se-space-supercomputer-1", "se-space-material-fabricator", "se-space-telescope"]:
    check(f"{name} still takes no productivity", not prod(name))
check("spaced copy of a machine without productivity is left alone", not prod("some-mod-machine-spaced"))
effects = list(raw["assembling-machine"]["se-space-manufactory"].allowed_effects.values())
check("other effects kept, productivity added once",
      sorted(effects) == ["consumption", "pollution", "productivity", "quality", "speed"], str(effects))

run({"sesf-productivity-in-space": False})
check("productivity setting off: space assembler takes none", not prod("se-space-assembling-machine"))
check("productivity setting off: grounded copy takes none", not prod("se-space-assembling-machine-grounded"))
check("productivity setting off: fuel refinery loses it in space", not prod("se-fuel-refinery-spaced"))

run({"sesf-allow-material-fabricator": False, "sesf-allow-telescopes": False, "sesf-work-on-landed-ships": False,
     "sesf-allow-meteor-defence": True})
am = raw["assembling-machine"]
check("fabricator stays banned when its setting is off",
      bool(am["se-space-material-fabricator"].collision_mask.layers["moving_tile"]))
check("telescopes stay banned when their setting is off",
      bool(am["se-space-telescope-radio"].collision_mask.layers["moving_tile"]))
check("particle collider still allowed", not am["se-space-particle-collider"].collision_mask.layers["moving_tile"])
check("meteor defence allowed when its setting is on",
      not raw["ammo-turret"]["se-meteor-defence-container"].collision_mask.layers["moving_tile"])
check("meteor defence gets no tooltip line it never had",
      raw["ammo-turret"]["se-meteor-defence-container"].custom_tooltip_fields is None
      and raw.item["se-meteor-defence"].custom_tooltip_fields is None)
check("grounded copies left as they are when landed-ship setting is off",
      ser(am["se-space-assembling-machine-grounded"].crafting_categories) == "{crafting}")

print()
print(f"{len(failures)} failure(s)" if failures else "all checks passed")
sys.exit(1 if failures else 0)
