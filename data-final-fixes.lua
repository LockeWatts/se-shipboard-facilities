local shared = require("shared")
local data_util = require("__space-exploration__.data_util")

local SHIP_LAYER = "moving_tile"
local SUFFIX_GROUNDED = "-grounded"

local function item_placing(name)
  for _, item in pairs(data.raw.item) do
    if item.place_result == name then return item end
  end
end

-------------------------------------------------------------------------------
-- Unbanning buildings from ships
-------------------------------------------------------------------------------
-- Space Exploration keeps some buildings off spaceships with one collision layer.
-- Spaceship floor is on that layer, and so is each banned building. Space
-- Exploration adds it in its own data stages, which run before this file because
-- this mod depends on it. Taking the layer off lets the building be placed on a
-- ship, and keeps it from being destroyed when the ship moves.
--
-- Space Exploration makes "-grounded" copies (see below) only for buildings that
-- could be on a ship, so the buildings unbanned here have none. That is what lets
-- them keep working when a ship lands.

-- Space Exploration lists where a building cannot be placed in its tooltip, and
-- copies that line to the item. Where the line exists it is rebuilt from the new
-- collision mask. Some buildings, such as the meteor defence, never had one.
local function has_placement_line(prototype)
  for _, field in pairs(prototype.custom_tooltip_fields or {}) do
    if field.key == "cannot-be-placed-on" then return true end
  end
  return false
end

local function refresh_tooltips(prototype)
  if has_placement_line(prototype) then
    data_util.collision_description(prototype)
  end
  local item = item_placing(prototype.name)
  if item and has_placement_line(item) then
    data_util.collision_description_sub(item, prototype.collision_mask)
  end
end

for _, group in ipairs(shared.groups) do
  if settings.startup[shared.setting_name(group)].value then
    for _, name in ipairs(group.names) do
      local prototype = data.raw[group.type] and data.raw[group.type][name]
      local layers = prototype and prototype.collision_mask and prototype.collision_mask.layers
      if layers and layers[SHIP_LAYER] then
        layers[SHIP_LAYER] = nil
        refresh_tooltips(prototype)
      end
    end
  end
end

-------------------------------------------------------------------------------
-- Productivity in space
-------------------------------------------------------------------------------
-- Space Exploration keeps productivity out of space in two ways. Its space
-- buildings are defined without the productivity effect, and a ground building
-- that may also be built in space is swapped there for a hidden "-spaced" copy
-- without it.
--
-- With the setting on, productivity is allowed wherever the same work allows it
-- on the ground: in the space buildings that do a ground building's job, and in
-- every "-spaced" copy whose original allows it. Nothing is changed about which
-- recipes accept productivity.
--
-- This runs before the landed-ships section so that grounded copies made there
-- pick up the change.
local SUFFIX_SPACED = "-spaced"

local function allow_productivity(prototype)
  local effects = prototype.allowed_effects
  if type(effects) == "string" then effects = { effects } end
  effects = effects or {}
  for _, effect in pairs(effects) do
    if effect == "productivity" then return end
  end
  table.insert(effects, "productivity")
  prototype.allowed_effects = effects
end

local function allows_productivity(prototype)
  local effects = prototype.allowed_effects
  if type(effects) == "string" then return effects == "productivity" end
  for _, effect in pairs(effects or {}) do
    if effect == "productivity" then return true end
  end
  return false
end

if settings.startup[shared.prefix .. "productivity-in-space"].value then
  local machines = data.raw["assembling-machine"]
  for _, name in ipairs(shared.productivity_machines) do
    for _, suffix in ipairs({ "", SUFFIX_GROUNDED, SUFFIX_SPACED }) do
      if machines[name .. suffix] then allow_productivity(machines[name .. suffix]) end
    end
  end

  for _, type in pairs({ "assembling-machine", "furnace", "lab", "beacon", "mining-drill", "rocket-silo" }) do
    for name, spaced in pairs(data.raw[type] or {}) do
      if string.sub(name, -#SUFFIX_SPACED) == SUFFIX_SPACED then
        local original = data.raw[type][string.sub(name, 1, -#SUFFIX_SPACED - 1)]
        if original and allows_productivity(original) then allow_productivity(spaced) end
      end
    end
  end
end

-------------------------------------------------------------------------------
-- Space buildings on landed ships
-------------------------------------------------------------------------------
-- When a ship lands on a planet, Space Exploration swaps each building that has a
-- hidden "-grounded" copy for that copy, and swaps it back when the ship returns
-- to space. The copy has no space recipes, so a landed ship's space assembling
-- machines, manufactories and the like stop working on the ground.
--
-- The copies are kept, so that saves which already hold grounded buildings load
-- unchanged, but each one is made the same as its original. The swap still
-- happens and loses nothing.
if settings.startup[shared.prefix .. "work-on-landed-ships"].value then
  for _, type in pairs({ "assembling-machine", "furnace" }) do
    for name, grounded in pairs(data.raw[type] or {}) do
      if string.sub(name, -#SUFFIX_GROUNDED) == SUFFIX_GROUNDED then
        local original = data.raw[type][string.sub(name, 1, -#SUFFIX_GROUNDED - 1)]
        if original then
          local copy = table.deepcopy(original)
          copy.name = name
          copy.hidden = true
          copy.placeable_by = grounded.placeable_by
          copy.localised_name = original.localised_name or { "entity-name." .. original.name }
          copy.localised_description = original.localised_description or { "entity-description." .. original.name }
          data.raw[type][name] = copy
        end
      end
    end
  end
end
