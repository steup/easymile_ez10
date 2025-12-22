# Easymile GPS

This repository contains utilities to receive GPS Positions from the shuttles two antennas and compute the shuttles heading based on the vehicle geometry / differences in positioning.

Additionally, there's an artifically added noise node to demonstrate the shuttles localization even under adverse GPS-Connectivity conditions.

## Usage

Once everything is started, call this service to start or stop the additional noise:

```bash
# TODO: this pauses the noise, right?
rosservice call /vehicle_1/gps_pause_noise/pause true
# TODO: this noises the pause, wut?
rosservice call /vehicle_1/gps_pause_noise/noise false
```



