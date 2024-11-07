# Message to determine the overall electrical and mechanical state of the Shuttle
# and its batteries (and its position in relation to the inductive ground assembly).
Header header   # generic ROS message header

float32 dx    # x position in relation to the centre of the ground assembly [m]
float32 dy    # y position in relation to the centre of the ground assembly [m]

float32 bms_current   # overall bms current [A]
float32 bms_voltage   # overall bms voltage [V]
float32 bms_soc   # overall bms state of charge [%]

BatteryCellState[4] battery_pack   # CAN msgs concerning the battery packs

bool ebrake     # state of the mode estop (brakes) [TRUE-active, FALSE-inactive]
bool charging   # state of the charging process (initiated by ground assembly) [TRUE-charging, FALSE-inactive]
