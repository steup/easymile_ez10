## Localization Methods

This directory contains a collection of (more or less WIP) localization metehods that can be plugged and played as part of the navigation stack.

As common interface each launchfile is given:

- **vehicle_id** (for tf-prefixing etc)
- **map_dir** + **map_name**: path (without suffix) to the map-file to localize and navigate within
- **map_topic** topic on which the nav-stack can expect the 2d-map