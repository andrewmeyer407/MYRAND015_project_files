import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rc

#For Latex fonts 
rc('text', usetex=True)
rc('font', family='serif', serif=['Computer Modern'])

#File paths
file_path1 = "Code/OpenMV/Logs/counter_64x64.txt"
# file_path2 = "Code/OpenMV/Logs/chess_128x128.txt"

#Defining lists
times_list1 = []
pos_x_list1 = []
pos_y_list1 = []

# times_list2 = []
# pos_x_list2 = []
# pos_y_list2 = []

#Read file/s and extract data
with open(file_path1, 'r') as f1:
    for line1 in f1:
        parts1 = line1.strip().split()
        if len(parts1) >= 3:  # Ensure time, x, y
            try:
                t = float(parts1[0])
                x = float(parts1[1])
                y = float(parts1[2])
                times_list1.append(t)
                pos_x_list1.append(x)
                pos_y_list1.append(y)
            except ValueError:
                pass  # Skip lines that aren't valid numbers

# with open(file_path2, 'r') as f2:
#     for line2 in f2:
#         parts2 = line2.strip().split()
#         if len(parts2) >= 3:  # Ensure time, x, y
#             try:
#                 t = float(parts2[0])
#                 x = float(parts2[1])
#                 y = float(parts2[2])
#                 times_list2.append(t)
#                 pos_x_list2.append(x)
#                 pos_y_list2.append(y)
#             except ValueError:
#                 pass  # Skip lines that aren't valid numbers

#Convert to numpy arrays for plotting
times1 = np.array(times_list1)
pos_x1 = np.array(pos_x_list1)
pos_y1 = np.array(pos_y_list1)

# times2 = np.array(times_list2)
# pos_x2 = np.array(pos_x_list2)
# pos_y2 = np.array(pos_y_list2)

#Convert to mm
pos_x_mm1 = pos_x1 * 1000
pos_y_mm1 = pos_y1 * 1000

# pos_x_mm2 = pos_x2 * 1000
# pos_y_mm2 = pos_y2 * 1000

#Plot Data
plt.figure(figsize=(10, 8))

#X
plt.subplot(2, 1, 1)
plt.plot(times1, pos_x_mm1, color='green', linewidth=2, label=r"128 $\times$ 128")
#plt.plot(times2, pos_x_mm2, color='blue', linewidth=2, label=r"128 $\times$ 128")
plt.xlabel(r"Time (s)")
plt.ylabel(r"X Position (mm)")
plt.ylim(-80,80)
plt.grid(True)
#plt.legend()
plt.title(r"Optical Flow Position vs Time: Counter Top (64 $\times$ 64)")

#Y
plt.subplot(2, 1, 2)
plt.plot(times1, pos_y_mm1, color='green', linewidth=2, label=r"128 $\times$ 128")
#plt.plot(times2, pos_y_mm2, color='blue', linewidth=2, label=r"128 $\times$ 128")
plt.xlabel(r"Time (s)")
plt.ylabel(r"Y Position (mm)")
plt.ylim(-80,80)
plt.grid(True)
#plt.legend()

plt.tight_layout()
plt.savefig('Main Report_old/Figures/Graphs/counter_64x64.png', dpi=300, bbox_inches='tight')
plt.show()
