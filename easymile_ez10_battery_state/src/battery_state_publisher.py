#! /usr/bin/env python
from pathlib import Path

import rospy
import rospkg

from easymile_ez10_canbus_msgs.msg import BatteryCellState

#can includes
import cantools
import cantools.database
import can


def fill_ros_message(ros_msg, can_msg_data, message_keys, id):
    #if 'Batt_0_Gauge' in message_data:
    #    print(f"Type: {message_data.get('Batt_0_Gauge')}"

    #if any of the message fields contain none valid is false
    msg_valid = True

    ros_msg.battery_id = id
    for key in message_keys.keys():
        if key in can_msg_data:
            #print(f"Found {key} in message {can_msg_data}")
            try:
                setattr(ros_msg, message_keys.get(key), can_msg_data.get(key))
            except Exception as ex:
                print(ex)
        else:
            if getattr(ros_msg,message_keys.get(key)) is None:
                msg_valid = False

    return msg_valid


def reset_ros_message(ros_msg, message_keys):
    for ros_key in message_keys.values():
        try:
            setattr(ros_msg,ros_key,None)
        except Exception as ex:
            print(ex)

def can_receive(): 
    rospy.init_node('ez10_battery_state_publisher')
    
    rospack = rospkg.RosPack()
    pkg_dir = Path(rospack.get_path('easymile_ez10_battery_state'))

    dbc_path = pkg_dir / "DBC/Manual_DBC.dbc"

    db = cantools.database.load_file(dbc_path)
    print(db)
    can_bus = can.interface.Bus('can0', bustype='socketcan')

    #Create publisher for can messages
    pubs = [
        rospy.Publisher(f"canbus/bms{i}", BatteryCellState, queue_size=10)
        for i in range(4)
    ]
    
    #Create ros-messages for can publishing
    msgs = [BatteryCellState() for _ in range(4)]
    

    #Needed Values
    keys_bms_0 = {'Batt_0_Voltage' : 'voltage',
                  'Batt_0_Current' : 'current',
                  'Batt_0_Gauge' : 'soc',
                  'Batt_0_SubMode' : 'sub_mode'}
    
    keys_bms_1 = {'Batt_1_Voltage' : 'voltage',
                  'Batt_1_Current' : 'current',
                  'Batt_1_Gauge' : 'soc',
                  'Batt_1_SubMode' : 'sub_mode'}
    
    keys_bms_2 = {'Batt_2_Voltage' : 'voltage',
                  'Batt_2_Current' : 'current',
                  'Batt_2_Gauge' : 'soc',
                  'Batt_2_SubMode' : 'sub_mode'}
    
    keys_bms_3 = {'Batt_3_Voltage' : 'voltage',
                  'Batt_3_Current' : 'current',
                  'Batt_3_Gauge' : 'soc',
                  'Batt_3_SubMode' : 'sub_mode'}
    
    #Initialize Values with None
    reset_ros_message(msgs[0], keys_bms_0)
    reset_ros_message(msgs[1], keys_bms_1)
    reset_ros_message(msgs[2], keys_bms_2)
    reset_ros_message(msgs[3], keys_bms_3)

    
    #print(f"Test Spannung: {getattr(ros_msg_bms0, 'voltage')}")
    #print(f"Test Strom: {getattr(ros_msg_bms0, 'current')}")

    print(f"Batt 0 Keys: {keys_bms_0.keys()}")
        


    while not rospy.is_shutdown():
        try:
            message = can_bus.recv()
            message_data = db.decode_message(message.arbitration_id, message.data)

            if fill_ros_message(msgs[0], message_data, keys_bms_0, 0):
                print("Batt0 Message was valid")
                print(f"Batt0 Message: {msgs[0]}")
                pubs[0].publish(msgs[0])
                reset_ros_message(msgs[0],keys_bms_0)

            if fill_ros_message(msgs[1], message_data, keys_bms_1, 1):
                print("Batt1 Message was valid")
                print(f"Batt1 Message: {msgs[1]}")
                pubs[1].publish(msgs[1])
                reset_ros_message(msgs[1],keys_bms_1)

            if fill_ros_message(msgs[2], message_data, keys_bms_2, 2):
                print("Batt2 Message was valid")
                print(f"Batt2 Message: {msgs[2]}")
                pubs[2].publish(msgs[2])
                reset_ros_message(msgs[2],keys_bms_2)
            
            if fill_ros_message(msgs[3], message_data, keys_bms_3, 3):
                print("Batt3 Message was valid")
                print(f"Batt3 Message: {msgs[3]}")
                pubs[3].publish(msgs[3])
                reset_ros_message(msgs[3],keys_bms_3)


            #print(f"Batt0 Message: {ros_msg_bms0}")
            #print(f"Batt1 Message: {ros_msg_bms1}")
            #print(f"Batt2 Message: {ros_msg_bms2}")
            #print(f"Batt3 Message: {ros_msg_bms3}")



        except Exception as ex:
            pass


if __name__ == '__main__':
    try:
        can_receive()
    except rospy.ROSInterruptException:
        pass

