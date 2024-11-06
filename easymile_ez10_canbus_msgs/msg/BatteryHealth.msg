std_msgs/Header header

uint8 state_of_charge #[%]
uint16 pack_capacity #[Wh/10 ?]
uint16 pack_count
float32 temperature #[°C]
uint8 status #[0 = Ready, Run, Downgraded, Charging, Error = 4]
