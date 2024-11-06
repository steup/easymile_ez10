std_msgs/Header header

bool estop_mode_not_triggered       # eStop is not triggered - is TRUE if eStop is not triggered
bool rearming_state                 # rearming request in work - is TRUE until a rearming request is completed, even if it failed
bool safety_disabled                # safety chain is active - is TRUE if active and FALSE if disabled
bool estop_button_not_triggered     # eStop buttons NOT pushed - is TRUE if buttons are not pushed (just Hardware Buttons)
