import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
def plot_figure(filename,dict_kinematics,speed_dict, first_frame, last_frame,euler_order):
    head_rot_z = dict_kinematics["head_rot_z"]
    head_rot_y = dict_kinematics["head_rot_y"]
    head_rot_x = dict_kinematics["head_rot_x"]
    head_in_thorax = dict_kinematics["head_in_thorax"]
    head_in_global = dict_kinematics["head_in_global"]
    ground_to_thorax_euler = dict_kinematics["ground_to_thorax_euler"]
    ground_to_head_euler = dict_kinematics["ground_to_head_euler"]
    thorax_to_head_euler = dict_kinematics["thorax_to_head_euler"]
    head_to_head_euler = dict_kinematics["head_to_head_euler"]
    # speed data
    speed = speed_dict["speed"]
    speed_filtered_pre = speed_dict["speed_filtered_pre"]
    speed_filtered_post = speed_dict["speed_filtered_post"]
    speed_at_impact = speed_dict["speed_at_impact"]
    impact_frame = speed_dict["impact_frame"]

    frame = np.arange(first_frame, last_frame, dtype=int)

    # to find euler index find the index of each letter in the euler_order string
    # Check all letters are in the string
    assert "z" in euler_order.lower()
    assert "y" in euler_order.lower()
    assert "x" in euler_order.lower()
    
    ind_euler_z = euler_order.lower().index("z")
    ind_euler_y = euler_order.lower().index("y")
    ind_euler_x = euler_order.lower().index("x")


    # Plot Head Rotations
    plt.figure(figsize=(12, 6))
    plt.subplot(1,3, 1)
    plt.plot(frame, head_rot_z, label='Head_RotZ')
    plt.plot(frame, head_to_head_euler[ind_euler_z, :], label='Head_to_Head', linestyle='-.')
    plt.plot(frame, ground_to_thorax_euler[ind_euler_z, :], label='Ground_to_Thorax', linestyle='--')
    plt.plot(frame, ground_to_head_euler[ind_euler_z, :], label='Ground_to_Head', linestyle=':')
    plt.plot(frame, thorax_to_head_euler[ind_euler_z, :], label='Thorax_to_Head', linestyle='-.')
    plt.axvline(x=impact_frame, color='r', linestyle='--', label='Impact Frame')
    plt.title('Head Rotations Z')
    plt.xlabel('Frame')
    plt.ylabel('Rotation (rad)')
    plt.legend()

    plt.subplot(1,3, 2)
    plt.plot(frame, head_rot_y, label='Head_RotY')
    plt.plot(frame, head_to_head_euler[ind_euler_y, :], label='Head_to_Head', linestyle='-.')
    plt.plot(frame, ground_to_thorax_euler[ind_euler_y, :], label='Ground_to_Thorax', linestyle='--')
    plt.plot(frame, ground_to_head_euler[ind_euler_y, :], label='Ground_to_Head', linestyle=':')
    plt.plot(frame, thorax_to_head_euler[ind_euler_y, :], label='Thorax_to_Head', linestyle='-.')
    plt.axvline(x=impact_frame, color='r', linestyle='--', label='Impact Frame')
    plt.title('Head Rotations Y')
    plt.xlabel('Frame')
    plt.ylabel('Rotation (rad)')
    plt.legend()

    plt.subplot(1,3, 3)
    plt.plot(frame, head_rot_x, label='Head_RotX')
    plt.plot(frame, head_to_head_euler[ind_euler_x, :], label='Head_to_Head', linestyle='-.')
    plt.plot(frame, ground_to_thorax_euler[ind_euler_x, :], label='Ground_to_Thorax', linestyle='--')
    plt.plot(frame, ground_to_head_euler[ind_euler_x, :], label='Ground_to_Head', linestyle=':')
    plt.plot(frame, thorax_to_head_euler[ind_euler_x, :], label='Thorax_to_Head', linestyle='-.')
    plt.axvline(x=impact_frame, color='r', linestyle='--', label='Impact Frame')
    plt.title('Head Rotations X')
    plt.xlabel('Frame')
    plt.ylabel('Rotation (rad)')
    plt.legend()
    plt.grid()

    figure_name = Path(filename).stem
    folder_figure = Path(filename).parent / "figures"
    if not folder_figure.exists():
        folder_figure.mkdir(parents=True, exist_ok=True)
    plt.savefig(folder_figure / f"{figure_name}_head_rotations.png")
    
    plt.figure(figsize=(12, 6))
    # Plot Impactor Speed
    plt.plot(frame, speed, label='Impactor Speed', color='orange')
    plt.plot(frame, speed_filtered_pre, label='Impactor Speed Filtered Pre', color='green')
    plt.plot(frame, speed_filtered_post, label='Impactor Speed Filtered Post', color='blue')
    plt.axvline(x=impact_frame, color='r', linestyle='--', label='Impact Frame')
    plt.title('Impactor Speed')
    plt.xlabel('Frame')
    plt.ylabel('Speed (m/s)')
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.savefig(folder_figure / f"{figure_name}_impactor_speed.png")
    # Plot Head Positions
    plt.figure(figsize=(12, 6))
    plt.plot(frame, head_in_thorax[0, :]-head_in_thorax[0, 0], label='Head_Position_In_Thorax_X')
    plt.plot(frame, head_in_thorax[1, :]-head_in_thorax[1, 0], label='Head_Position_In_Thorax_Y')
    plt.plot(frame, head_in_thorax[2, :]-head_in_thorax[2, 0], label='Head_Position_In_Thorax_Z')
    plt.plot(frame, head_in_global[0, :]-head_in_global[0, 0], label='Head_Position_In_Global_X', linestyle='--')
    plt.plot(frame, head_in_global[1, :]-head_in_global[1, 0], label='Head_Position_In_Global_Y', linestyle='--')
    plt.plot(frame, head_in_global[2, :]-head_in_global[2, 0], label='Head_Position_In_Global_Z', linestyle='--')
    plt.axvline(x=impact_frame, color='r', linestyle='--', label='Impact Frame')
    plt.title('Head Positions in Thorax Frame')
    plt.xlabel('Frame')
    plt.ylabel('Position (m)')
    plt.legend()
    plt.grid()

    plt.tight_layout()
    plt.savefig(folder_figure / f"{figure_name}_head_positions.png")

    plt.close('all')