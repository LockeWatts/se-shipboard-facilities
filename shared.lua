-- The Space Exploration buildings this mod can let onto spaceships, grouped by the
-- startup setting that controls them. Every one is a plain crafting building or lab:
-- Space Exploration's runtime scripts keep no state for them, so moving a ship
-- clones them like any other machine.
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
}

function shared.setting_name(group)
  return shared.prefix .. "allow-" .. group.key
end

return shared
