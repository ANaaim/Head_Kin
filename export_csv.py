import pandas as pd
import numpy as np
from pathlib import Path
def export_csv(filename,dict_kinematics,speed_dict, first_frame, last_frame,euler_order):
    """
    """
    head_rot_z = dict_kinematics["head_rot_z"]
    head_rot_y = dict_kinematics["head_rot_y"]
    head_rot_x = dict_kinematics["head_rot_x"]
    head_in_thorax_trans = dict_kinematics["head_in_thorax_trans"]
    head_in_global_trans = dict_kinematics["head_in_global_trans"]
    thorax_in_ground_rot = dict_kinematics["thorax_in_ground_rot"]
    head_in_ground_rot = dict_kinematics["head_in_ground_rot"]
    head_in_thorax_rot = dict_kinematics["head_in_thorax_rot"]
    head_in_head_euler = dict_kinematics["head_in_head_rot"]

    # speed data
    speed = speed_dict["speed"]
    speed_filtered_pre = speed_dict["speed_filtered_pre"]
    speed_filtered_post = speed_dict["speed_filtered_post"]
    speed_at_impact = speed_dict["speed_at_impact"]
    impact_frame = speed_dict["impact_frame"]
    displacement = speed_dict["displacement"]
   

    if euler_order.lower() == "zyx":
        ind_euler_z = 0
        ind_euler_y = 1
        ind_euler_x = 2
    # TODO : CHANGE NAME CONVENTION FOR UNITY (everything should ne toto_in_tata_rotortrans)
    # Create DataFrame
    frame = np.arange(first_frame, last_frame, dtype=int)
    df = pd.DataFrame({
        "Frame": frame,
        "Head_RotZ": head_rot_z,
        "Head_RotY": head_rot_y,
        "Head_RotX": head_rot_x,
        "Head_Position_In_Thorax_X": head_in_thorax_trans[0, :],
        "Head_Position_In_Thorax_Y": head_in_thorax_trans[1, :],
        "Head_Position_In_Thorax_Z": head_in_thorax_trans[2, :],
        "Head_Position_In_Global_X": head_in_global_trans[0, :],
        "Head_Position_In_Global_Y": head_in_global_trans[1, :],  
        "Head_Position_In_Global_Z": head_in_global_trans[2, :],
        "Thorax_In_Ground_RotZ": thorax_in_ground_rot[ind_euler_z, :],
        "Thorax_In_Ground_RotY": thorax_in_ground_rot[ind_euler_y, :],
        "Thorax_In_Ground_RotX": thorax_in_ground_rot[ind_euler_x, :],
        "Head_In_Ground_RotZ": head_in_ground_rot[ind_euler_z, :],
        "Head_In_Ground_RotY": head_in_ground_rot[ind_euler_y, :],
        "Head_In_Ground_RotX": head_in_ground_rot[ind_euler_x, :],
        "Head_In_Thorax_RotZ": head_in_thorax_rot[ind_euler_z, :],
        "Head_In_Thorax_RotY": head_in_thorax_rot[ind_euler_y, :],
        "Head_In_Thorax_RotX": head_in_thorax_rot[ind_euler_x, :],
        "Head_In_Head_RotZ": head_in_head_euler[ind_euler_z, :],
        "Head_In_Head_RotY": head_in_head_euler[ind_euler_y, :],
        "Head_In_Head_RotX": head_in_head_euler[ind_euler_x, :],
        "Impactor_Displacement X": displacement[0,:],
        "Impactor_Displacement Y": displacement[1,:],
        "Impactor_Displacement Z": displacement[2,:],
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