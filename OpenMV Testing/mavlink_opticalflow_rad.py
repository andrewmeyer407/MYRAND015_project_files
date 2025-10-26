# mavlink_optical_flow - By: Andrew Meyer - Thu Oct 2 2025

import sensor, time, machine, struct, math


UART_BAUDRATE = 115200                                      #Baudrate for UART
uart = machine.UART(3,UART_BAUDRATE, timeout_char=1000)     #Configure UART3 (Pin P4)
MAV_system_id = 1                                           #Default system ID for PX4
MAV_component_id = 0x54                                     #Random component ID (can be changed)
packet_sequence = 0                                         #Tracking no. of packets (intrements each time)

MAV_OPTICALFLOW_RAD_msgid = 106                             #Official MAVLink ID for OPTICAL_FLOW_RAD
MAV_OPTICALFLOW_RAD_extra_crc = 138                         #MAVLink Header for OPTICAL_FLOW_RAD (Not sure what is does yet)

#Camera Geometry Information
H_FOV_DEG = 60                                              #Horizontal camera FOV (deg)
V_FOV_DEG = 45                                              #Vertical Camera FOV (deg)
H_FOV = H_FOV_DEG *(3.14159/180)                            #Horizontal camera FOV (rad)
V_FOV = V_FOV_DEG *(3.14159/180)                            #Vertical camera FOV (rad)

CAMERA_ROT_DEG = -45                                        #Accounting for the 45deg mounting offset
CAMERA_ROT_RAD = CAMERA_ROT_DEG * (3.14159 / 180.0)
cos_theta = math.cos(CAMERA_ROT_RAD)
sin_theta = math.sin(CAMERA_ROT_RAD)

#Camera Initialisation
sensor.reset()
sensor.set_pixformat(sensor.GRAYSCALE)
sensor.set_framesize(sensor.B64X64)
sensor.skip_frames(time=2000)

clock = time.clock()

#Create Extra Frame Buffer for Optical Flow
extra_fb = sensor.alloc_extra_fb(sensor.width(), sensor.height(), sensor.GRAYSCALE) #Allocates 2nd image buffer in RAM
extra_fb.replace(sensor.snapshot())                         #Stores previous frame

#MAVLink Checksum (CRC) function for PX4 OPTICAL_FLOW_RAD
def checksum(data, extra):
    output = 0xFFFF
    for i in range(len(data)):
        tmp = data[i] ^ (output & 0xFF)
        tmp = (tmp ^ (tmp<<4)) & 0xFF
        output = ((output>>8) ^ (tmp<<8) ^ (tmp<<3) ^ (tmp>>4)) & 0xFFFF
    tmp = extra ^ (output & 0xFF)
    tmp = (tmp ^ (tmp<<4)) & 0xFF
    output = ((output>>8) ^ (tmp<<8) ^ (tmp<<3) ^ (tmp>>4)) & 0xFFFF
    return output

#Main Loop Setup
prev_us = time.ticks_us()                                   #Timestamp of previous frame
IMAGE_W = sensor.width()
IMAGE_H = sensor.height()                                   #IMAGE_W, IMAGE_H -> resolution

start_us = time.ticks_us()

#Main Loop
while True:
    #Takes a new image
    clock.tick()
    img = sensor.snapshot()

    #Calculates elapsed time since previous image/frame
    now_us = time.ticks_us()
    dt_us = now_us - prev_us
    if dt_us <= 0:
        dt_us = 10000                                       #Overflow check - fall back to 10ms
    prev_us = now_us

    #Find displacement
    displacement = extra_fb.find_displacement(img)          #Compare the new and old frames
    extra_fb.replace(img)                                   #and return x_translation, y_translation, response()

    #Radian Conversion (pixels -> radians)

    pixel_dx = displacement.x_translation()                 #positive -> right (OpenMV convension)
    pixel_dy = displacement.y_translation()                 #positive -> down (OpenMV convension)

    #Simple small angle approximation used: rad_per_pixel = (FOV_rad / image_pixels)
    # Convert pixels -> radians
    x_cam = pixel_dx * (H_FOV / IMAGE_W)
    y_cam = pixel_dy * (V_FOV / IMAGE_H)

    # Rotate from camera frame -> FCU/body frame.
    '''the following section of integrated_x/y variable shows the rotation matrix calcultion.
    The rotated values are parsed via UART (flashed on the camera) and the non-rotated values
    are printed to the serial monitor for data logging'''

    #integrated_x = cos_theta * x_cam - sin_theta * y_cam
    #integrated_y = sin_theta * x_cam + cos_theta * y_cam

    integrated_x = x_cam
    integrated_y = y_cam

    # Position estimation (approximate)
    ASSUMED_HEIGHT = 0.105 # Distance from camera to surface while on the test platform
    if 'pos_x' not in locals():
        pos_x = 0.0
        pos_y = 0.0

    # Convert angular displacement to linear (approx)
    dx = integrated_x * ASSUMED_HEIGHT
    dy = integrated_y * ASSUMED_HEIGHT

    pos_x += dx
    pos_y += dy

    #Integrated gyro terms (no gyros on the camera, so all zero)
    int_xgyro = 0
    int_ygyro = 0
    int_zgyro = 0

    distance = -1.0                  #Vertical distance - negative indicates to PX4 that there is no distance information
    time_delta_distance_us = 0      #This will be filled in later by the VL53L1X sensor

    #Measurement Quality information
    quality = int(max(0.0, min(1.0, displacement.response())) * 255)

    #Creating Optical Flow Payload
    time_usec = int(now_us) & 0xFFFFFFFF    #Current time in microseconds
    integration_time_us = max(0, int(dt_us))

    integrated_x = float(integrated_x)
    integrated_y = float(integrated_y)

    int_xgyro = float(int_xgyro)          #Gyro integrations (not used)
    int_ygyro = float(int_ygyro)
    int_zgyro = float(int_zgyro)

    distance = float(distance)
    time_delta_distance_us = max(0, int(time_delta_distance_us))

    temperature = 0
    temperature = max(-32768, min(32767, int(temperature)))

    sensor_id = 1
    sensor_id = max(0, min (255, int(sensor_id)))

    quality = max(0, min(255, int(displacement.response() * 255)))

    #Payload packing
    payload = struct.pack(
        "<QIfffffIfhBB",
        time_usec,                  #Timestamp (us)
        integration_time_us,        #Time since last frame
        integrated_x,        #Angular displacement (rad)
        integrated_y,
        int_xgyro,           #Gyro integrations (not used)
        int_ygyro,
        int_zgyro,
        time_delta_distance_us,     #For rangefinder sync (not used)
        distance,            #(float) Distance to ground (-1.0 for now)
        temperature,           # (int?)dummy variable
        sensor_id,             # (int) sensor ID - 1
        quality,               # (int) 0 -> 255
    )

    #Building MAVLink Packet
    packet_header = struct.pack("<bbbbb%ss" % len(payload), len(payload), (packet_sequence & 0xFF), MAV_system_id, MAV_component_id, MAV_OPTICALFLOW_RAD_msgid, payload)
    packet_sequence = (packet_sequence + 1) & 0xFF

    full_message = struct.pack("<b%dsH" % len(packet_header), 0xFE, packet_header, checksum(packet_header, MAV_OPTICALFLOW_RAD_extra_crc))

    uart.write(full_message)

    now_us = time.ticks_us()
    elapsed_s = (now_us - start_us) / 1_000_000.0  # Convert microseconds to seconds

    #print("int_x{:.5f} int_y{:.5f} dit_us:{} Q:{}".format(integrated_x, integrated_y, integration_time_us, quality))
    print(elapsed_s, pos_x, pos_y)






