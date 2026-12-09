from pathlib import Path
from pyorerun import BiorbdModel,PhaseRerun, PyoMarkers

import numpy as np
import biorbd
from biobuddy import C3dData
import pandas as pd
import calculate_speed
import extract_kinematic
import detect_impact
import export_csv



def main(filename, model_name, euler_order: str = "zyx", plot_figures: bool = False, show: bool = True):
    
    # Load a predefined model
    model = biorbd.Model(model_name)
    trial = C3dData(filename)
    nb_frames = trial.nb_frames

    ## CALCULATION OF THE GENERALIZED COORDINATES
    first_frame = trial.ezc3d_data.parameters["PROCESSING"]["Cropped Measurement Start Frame"]["value"][0]
    last_frame = trial.ezc3d_data.parameters["PROCESSING"]["Cropped Measurement End Frame"]["value"][0]
    print(f"First frame: {first_frame}, last frame: {last_frame}")
    
    markerNames = [model.markerNames()[i].to_string() for i in range(len(model.markerNames()))]
    markers = trial.get_position(markerNames)[:3,:,:]
    IK = biorbd.InverseKinematics(model, markers)
    q_recons = IK.solve()

    # EXTRACTION OF KINEMATICS FROM THE GENERALIZED COORDINATES
    # Extract kinematics from the reconstructed generalized coordinates
    dict_kinematics = extract_kinematic.from_IK_q(q_recons, model, euler_order)
    head_rot_z = dict_kinematics["head_rot_z"]
    head_rot_y = dict_kinematics["head_rot_y"]
    head_rot_x = dict_kinematics["head_rot_x"]
    head_in_thorax = dict_kinematics["head_in_thorax"]
    head_in_global = dict_kinematics["head_in_global"]
    ground_to_thorax_euler = dict_kinematics["ground_to_thorax_euler"]
    ground_to_head_euler = dict_kinematics["ground_to_head_euler"]
    thorax_to_head_euler = dict_kinematics["thorax_to_head_euler"]
    head_to_head_euler = dict_kinematics["head_to_head_euler"]
    
    ## EXTRACTION OF THE IMPACTOR SPEED at impact
    # Calculate the speed of the impactor
    speed, speed_filtered_pre, speed_filtered_post = calculate_speed.impactor(filename, marker_to_use="Imp_R1")   
    # calculate impact time
    impact_frame = detect_impact.from_point_acceleration(speed,frequency=1000 ,first_frame_in_c3d=first_frame)
    speed_at_impact = calculate_speed.speed_at_impact(speed, impact_frame, first_frame = first_frame, frame_to_mean=10)
    dict_speed = {"speed": speed,
                "speed_filtered_pre": speed_filtered_pre,
                "speed_filtered_post": speed_filtered_post,
                "speed_at_impact": speed_at_impact,
                "impact_frame": impact_frame}
    euler_order = "zyx"
    export_csv.export_csv(filename,dict_kinematics,dict_speed, first_frame, last_frame,euler_order)
    
    if plot_figures:
        import matplotlib.pyplot as plt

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

    if show:
        nb_seconds = 3
        t_span = np.linspace(0, nb_seconds, nb_frames)
        model.name = "toto"
        model.markerNames
        model.nb_markers = len(model.markerNames())
        model.marker_names = model.markerNames()
        #model.options.show_gravity = False
        model_rerun = BiorbdModel(model_name)
        viz = PhaseRerun(t_span)
        viz.add_animated_model(model_rerun, q_recons,tracked_markers=PyoMarkers(data=markers, channels=markerNames,show_labels=False))
        viz.rerun("msk_model")
        # pause to see the model
        input("Press Enter to continue...")


if __name__ == "__main__":
    main("data/Pdr_sa_imp-s4_32_30deg.c3d", "Head.bioMod")