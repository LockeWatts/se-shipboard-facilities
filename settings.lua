local shared = require("shared")

local settings = {
  {
    type = "bool-setting",
    name = shared.prefix .. "work-on-landed-ships",
    setting_type = "startup",
    default_value = true,
    order = "a",
  },
  {
    type = "bool-setting",
    name = shared.prefix .. "productivity-in-space",
    setting_type = "startup",
    default_value = true,
    order = "a-b",
  },
}
for i, group in ipairs(shared.groups) do
  table.insert(settings, {
    type = "bool-setting",
    name = shared.setting_name(group),
    setting_type = "startup",
    default_value = group.default ~= false,
    order = string.format("b-%02d", i),
  })
end
data:extend(settings)
