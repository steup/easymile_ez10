# EasyMile EZ10 GUI

This package provides a custom RViz panel plugin for controlling the EasyMile EZ10 Navigation.

## Features

- **Route Selection**: A dropdown menu to switch between different routes (e.g., "Outer" and "Eight").
- **Start Button**: A button to trigger the navigation start.

## Implementation Details

The plugin is built using Qt5 and integrates directly into the RViz interface. It interacts with the rest of the ROS system via the following services:

- **`/gui/select_option`** (`std_srvs/SetBool`):
    - Triggered whenever the dropdown selection changes.
    - `data: false` corresponds to the **"Outer"** route.
    - `data: true` corresponds to the **"Eight"** route.
- **`/gui/start`** (`std_srvs/Empty`):
    - Triggered when the **"Start"** button is clicked.

## Usage in RViz

1. Start RViz:
   ```bash
   rviz
   ```
2. To add the control panel:
   - Go to the top menu bar.
   - Select **Panels** -> **Add New Panel**.
   - Expand the **easymile_ez10_gui** category.
   - Select **ControlPanel** and click **OK**.
3. The panel will appear in your RViz layout. You can dock it anywhere or leave it floating.
