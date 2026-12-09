import pandas as pd
import numpy as np
from pathlib import Path
def export_csv(filename,dict_kinematics,speed_dict, first_frame, last_frame,euler_order):
    """
    """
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
   

    if euler_order.lower() == "zyx":
        ind_euler_z = 0
        ind_euler_y = 1
        ind_euler_x = 2
    
    # Create DataFrame
    frame = np.arange(first_frame, last_frame, dtype=int)
    df = pd.DataFrame({
        "Frame": frame,
        "Head_RotZ": head_rot_z,
        "Head_RotY": head_rot_y,
        "Head_RotX": head_rot_x,
        "Head_Position_In_Thorax_X": head_in_thorax[0, :],
        "Head_Position_In_Thorax_Y": head_in_thorax[1, :],
        "Head_Position_In_Thorax_Z": head_in_thorax[2, :],
        "Head_Position_In_Global_X": head_in_global[0, :],
        "Head_Position_In_Global_Y": head_in_global[1, :],  
        "Head_Position_In_Global_Z": head_in_global[2, :],
        "Ground_to_Thorax_RotZ": ground_to_thorax_euler[ind_euler_z, :],
        "Ground_to_Thorax_RotY": ground_to_thorax_euler[ind_euler_y, :],
        "Ground_to_Thorax_RotX": ground_to_thorax_euler[ind_euler_x, :],
        "Ground_to_Head_RotZ": ground_to_head_euler[ind_euler_z, :],
        "Ground_to_Head_RotY": ground_to_head_euler[ind_euler_y, :],
        "Ground_to_Head_RotX": ground_to_head_euler[ind_euler_x, :],
        "Thorax_to_Head_RotZ": thorax_to_head_euler[ind_euler_z, :],
        "Thorax_to_Head_RotY": thorax_to_head_euler[ind_euler_y, :],
        "Thorax_to_Head_RotX": thorax_to_head_euler[ind_euler_x, :],
        "Head_to_Head_RotZ": head_to_head_euler[ind_euler_z, :],
        "Head_to_Head_RotY": head_to_head_euler[ind_euler_y, :],
        "Head_to_Head_RotX": head_to_head_euler[ind_euler_x, :],
        "Impactor_Speed (m/s)": speed,
        "Impactor_Speed_Filtered_Pre (m/s)": speed_filtered_pre,
        "Impactor_Speed_Filtered_Post (m/s)": speed_filtered_post
    })

    df["Impactor_Speed_At_Impact (m/s)"] = speed_at_impact
    df["Impact_Frame"] = impact_frame
    # Export to CSV in the same directory as the input file

    folder_subject = Path(filename).parent
    folder_csv = folder_subject / "kinematics"

    # Create the folder if it doesn't exist
    folder_csv.mkdir(parents=True, exist_ok=True)
    name_csv = folder_csv / f"{Path(filename).stem}.csv"
    df.to_csv(name_csv, index=False)
    print(f"Exported kinematics to {name_csv}")