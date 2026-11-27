# Space Exploration: Shipboard Facilities

Lets you build more of [Space Exploration](https://mods.factorio.com/mod/space-exploration)'s space buildings on spaceships, and keeps space buildings working when a ship lands.

## What it changes

**More buildings allowed on spaceships.** Space Exploration allows these on space platforms but not on ships. With this mod they can go on ships too:

- Material fabricator
- Particle collider
- Plasma generator
- Growth facility
- Genetics laboratory
- Astrometrics, gravimetrics and electromagnetics laboratories
- All five telescopes
- Space science lab

Their tooltips no longer list spaceships among the places they cannot be built.

**Meteor defence installation, if you turn it on.** Off by default. In flight it does nothing: meteor showers never fall on ships, and asteroids that hit a ship are not shot down by any meteor defence. On a landed ship it defends that planet and its orbit, as one built there would, so a single ship can carry planetary defence from outpost to outpost. It charges 2 GJ per shot from the ship's power.

**Productivity in space, where the ground allows it.** Space Exploration keeps productivity modules out of its space buildings. With this mod, the space buildings that do a ground building's job accept them:

- Space assembling machine and space manufactory
- Space biochemical laboratory (chemical plant and oil refinery work)
- Space thermodynamics laboratory (furnace work)
- Space radiation laboratory (centrifuge work)
- Space mechanical laboratory (pulveriser work)
- Space electromagnetics laboratory (two holmium recipes it shares with assembling machines)

A ground building that can also be built in space, such as the fuel refinery, keeps productivity there too.

Which recipes benefit is unchanged: only recipes that already allow productivity on the ground, such as plates, ingots, circuits and chemistry. Space science and data recipes still take none, and beacons are left as they are. This applies on space platforms as well as ships.

**Space buildings work on landed ships.** When a ship lands on a planet, Space Exploration normally stops its space buildings, such as space assembling machines and manufactories, from running space recipes until the ship returns to space. With this mod they keep working. The buildings listed above keep working on landed ships too.

This applies to any spaceship floor on a planet, not only to ships that have launched. Space buildings on floor that was never part of a ship, such as a ship still being built, work as they would in space, and the space science lab there takes every science pack.

## Settings

Everything except the meteor defence is on by default. Each building, or all the telescopes together, can be turned on or off in the startup settings, and so can productivity in space and the change for landed ships.

## Good to know

- Space Exploration keeps other buildings off ships as well: the dimensional anchor, energy transmitter, space elevator, rocket launch and landing pads, and probe silo. They are left banned here. Space Exploration's scripts keep their own records for them, and moving a ship might break those.
- Space-only buildings with no ground counterpart take no productivity modules: the other science laboratories, supercomputers, telescopes, particle accelerator and collider, and material fabricator.
- Ships still only take buildings that can go in space. Ordinary assembling machines, furnaces, belts and similar ground buildings stay off ships, as they stay off space platforms.

## Requirements

- Factorio 2.1
- Space Exploration 0.7.64 or later

## Credits

Space Exploration is by Earendel. This mod depends on it and contains none of its code or artwork.

Released under the MIT licence; see `LICENSE`.
