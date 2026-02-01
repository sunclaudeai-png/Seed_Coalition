water_terrain
=================

Lightweight water-terrain interaction daemon for Luanti/Minetest.

What it does
-----------
- Runs every few seconds (configurable) and scans an area around each connected player.
- Applies gradual, local terrain changes where water interacts with blocks. Example: sand submerged under water becomes clay after repeated wet intervals.

Configuration
-------------
Edit `mods/water_terrain/init.lua` to tune the following values near the top of the file:

- `scan_interval` — seconds between scans (default 5)
- `scan_radius` — radius around player to scan (default 6)
- `wet_ticks_to_change` — number of scan hits required to trigger conversion (default 12)

Extending rules
----------------
Rules are implemented in `apply_rules_at(pos)` — add more patterns using `minetest.get_node_or_nil`, tests on neighbors, and `minetest.set_node` to change blocks.

Performance notes
-----------------
This mod intentionally scans infrequently and only near connected players. Keep `scan_radius` small for crowded servers. If you need larger effects, consider sampling random positions or limiting to surface layers.

License
-------
Same license as this project. Use/modify as you like.
