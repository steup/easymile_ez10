# Easymile Navigation

This package configures and orchestrates a couple of localization approaches as well as a navigation stack

## Usage

The `navigation.launch` file sets-up and configures the localization method and nav-stack:

```bash
roslaunch easymile_ez10_nav navigation.launch
```

The two common arguments are:

- **method**: the localization method to start *(launchfile in `localization/`)*
- **enable_move_base**: boolean that includes the actual driving stack (false just enables passive localization)

## Localization

Each method should implement a `launch/localization/method.launch` file where it pulls in the required packages and launches their components.

## Navigation

Based on the shuttles current localization, we employ a **global planner** (a-star in a 2d-occpuancy grid) in combination with a **teb local planner** to compute trajectories and `cmd_vel`s that drive the shuttle around. 
