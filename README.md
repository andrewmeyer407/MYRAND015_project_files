The contents of the OpenMV Testing File contain:
- mavlink_opticalflow_rad.py: This is the python script that is flashed and run through the OpenMV IDE while connected to the OpenMV H7 R2 camera. It runs the optical flow algorithm and publishes the data to the serial moniter in the IDE, and also
publishes the data on UART3 via MAVLink.
- Log: This file contains the data logs from testing the camera, used for analysis.
- distance_extraction.py: This python script extracts the data from the files in Log (depending on the file path that is entered at the beginning of the script), and is plotted using matplotlib.
