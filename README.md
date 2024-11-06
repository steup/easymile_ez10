# Easymile EZ10 Meta Package

This package contains all our software required to start and simulate the Shuttle


## Canbus Msgs

Defines a set of messages for communication with the canbus. An ifak own (because NDA) canbus reader obtains the message from the propriotary canbus and convertes it into this generic set of messages.

## Description

This component provides a Robot Description of the EasyMile Shuttle.

## Wheel State Publisher

This node converts the information received via canbus-messages into joint_angles s.t. the URDF in RViz has wheels attached to the chassis and rotating in correspondence to the actual shuttle