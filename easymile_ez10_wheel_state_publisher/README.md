## Wheel State Publisher

The shuttle urdf contains a couple of joints representing the wheels. However, there arent any actuators that can be queried about their state. Instead, we only get wheel kinematics (speed over ground and steering angles). From this information we construct the respective joint angles and pulish them s.t. the urdf displays completely in rviz.