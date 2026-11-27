-- The Space Exploration buildings this mod can let onto spaceships, grouped by the
-- startup setting that controls them. Most are plain crafting buildings or labs:
-- Space Exploration's runtime scripts keep no state for them, so moving a ship
-- clones them like any other machine. The meteor defence does have script state,
-- but Space Exploration's meteor script already handles it being cloned with a
-- ship, as it does for the meteor point defence that is allowed on ships.
--
-- default : the setting's default value (true when left out)
local shared = {}

-- Prefix for every setting this mod adds.
shared.prefix = "sesf-"

shared.groups = {
  { key = "material-fabricator", type = "assembling-machine", names = { "se-space-material-fabricator" } },
  { key = "particle-collider", type = "assembling-machine", names = { "se-space-particle-collider" } },
  { key = "plasma-generator", type = "assembling-machine", names = { "se-space-plasma-generator" } },
  { key = "growth-facility", type = "assembling-machine", names = { "se-space-growth-facility" } },
  { key = "genetics-laboratory", type = "assembling-machine", names = { "se-space-genetics-laboratory" } },
  { key = "astrometrics-laboratory", type = "assembling-machine", names = { "se-space-astrometrics-laboratory" } },
  { key = "gravimetrics-laboratory", type = "assembling-machine", names = { "se-space-gravimetrics-laboratory" } },
  { key = "electromagnetics-laboratory", type = "assembling-machine", names = { "se-space-electromagnetics-laboratory" } },
  { key = "telescopes", type = "assembling-machine", names = {
    "se-space-telescope",
    "se-space-telescope-xray",
    "se-space-telescope-gammaray",
    "se-space-telescope-microwave",
    "se-space-telescope-radio",
  } },
  { key = "space-science-lab", type = "lab", names = { "se-space-science-lab" } },
  -- Off by default: on a landed ship it defends that planet and its orbit, so one
  -- ship can carry planetary defence from outpost to outpost.
  { key = "meteor-defence", type = "ammo-turret", names = { "se-meteor-defence-container" }, default = false },
}

-- Space buildings that do a ground building's job, and so may take productivity
-- modules when the productivity setting is on. Which recipes benefit is still up
-- to each recipe: Space Exploration only allows productivity on recipes in
-- ground crafting categories, so space science and data recipes gain nothing.
shared.productivity_machines = {
  "se-space-assembling-machine",         -- a copy of assembling machine 3
  "se-space-manufactory",                -- the same recipes, plus its own
  "se-space-biochemical-laboratory",     -- chemical plant and oil refinery
  "se-space-thermodynamics-laboratory",  -- furnace
  "se-space-radiation-laboratory",       -- centrifuge
  "se-space-mechanical-laboratory",      -- pulveriser
  "se-space-electromagnetics-laboratory", -- shares two holmium recipes with assembling machine 3
}

function shared.setting_name(group)
  return shared.prefix .. "allow-" .. group.key
end

return shared
