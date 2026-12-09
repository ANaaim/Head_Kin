from pathlib import Path
from pyorerun import BiorbdModel,PhaseRerun, PyoMarkers

import numpy as np
import biorbd
from biobuddy import C3dData
import pandas as pd
import calculate_speed

#
# This examples shows how to
#     1. Load a model
#     2. Generate data (should be acquired via real data)
#     3. Create a Kalman filter
#     4. Apply the Kalman filter (inverse kinematics)
#     5. Plot the kinematics (Q), velocity (Qdot) and acceleration (Qddot)
#
# Please note that this example will work only with the Eigen backend.
# Please also note that kalman will be VERY slow if compiled in debug
#




def main(filename, model_name, euler_order: str = "zyx", plot_figures: bool = False, show: bool = True):
    
    # Load a predefined model
    model = biorbd.Model(model_name)
    trial = C3dData(filename)
    nb_frames = trial.nb_frames
    name_dofs = [model.nameDof()[i].to_string() for i in range(model.nbQ())]
    dict_dof = {}
    for ind,name in enumerate(name_dofs):
        dict_dof[name] = ind

    first_frame = trial.ezc3d_data.parameters["PROCESSING"]["Cropped Measurement Start Frame"]["value"][0]
    last_frame = trial.ezc3d_data.parameters["PROCESSING"]["Cropped Measurement End Frame"]["value"][0]
    print(f"First frame: {first_frame}, last frame: {last_frame}")
    
    markerNames = [model.markerNames()[i].to_string() for i in range(len(model.markerNames()))]
    markers = trial.get_position(markerNames)[:3,:,:]
    IK = biorbd.InverseKinematics(model, markers)
    q_recons = IK.solve()
    q_2_export = q_recons[[dict_dof["Head_RotZ"]]]

    speed, speed_filtered_pre, speed_filtered_post = calculate_speed.impactor(filename, marker_to_use="Imp_R1")

    # export a csv of the kinematics containing the head rotation and the first frame time 
    
    # Compute time vector based on frame count and sampling frequency
    frame = np.arange(first_frame, last_frame, dtype=int)
    # Extract Head_RotZ values
    head_rot_z = q_recons[dict_dof["Head_RotZ"], :]
    head_rot_y = q_recons[dict_dof["Head_RotY"], :]
    head_rot_x = q_recons[dict_dof["Head_RotX"], :]

    # extract all the JCS from the model
    nb_segment = model.nbSegment()
    nb_frames = q_recons.shape[1]
    homogeneous_matrices = np.zeros((4, 4, nb_segment, nb_frames))
    for ind_frame in range(nb_frames):
        q_frame = q_recons[:, ind_frame]
        all_jcs = model.allGlobalJCS(q_frame)
        for seg in range(nb_segment):
            jcs = all_jcs[seg]
            jcs_rot = jcs.to_array()
            homogeneous_matrices[:, :, seg, ind_frame] = jcs_rot
            # export the rotation matrix to a csv file
    dict_seg = {}
    for ind_seg,seg in enumerate(model.segments()):
        seg_name = model.segment(ind_seg).name().to_string()
        dict_seg[seg_name] = ind_seg

    # get teh translation matrix of the head segment express in the thorax segment
    head_in_thorax = np.zeros((3, nb_frames))
    head_in_global = np.zeros((3, nb_frames))
    head_idx = dict_seg["Head"]
    thorax_idx = dict_seg["Thorax"]
    ground_frame = np.zeros((4,4))
    ground_frame[0,0] = 1.0
    ground_frame[1,2] = -1.0
    ground_frame[2,1] = 1.0
    ground_frame[3,3] = 1.0

    ground_to_thorax_euler = np.zeros((3, nb_frames))
    ground_to_head_euler = np.zeros((3, nb_frames))
    thorax_to_head_euler = np.zeros((3, nb_frames))
    head_to_head_euler = np.zeros((3, nb_frames))

    for ind_frame in range(nb_frames):
        head_pos = homogeneous_matrices[:3, 3, head_idx, ind_frame]
        thorax_pos = homogeneous_matrices[:3, 3, thorax_idx, ind_frame]
        if ind_frame ==0:
            head_ref = homogeneous_matrices[:3, :3, head_idx, 0]
        
        head_in_thorax[:, ind_frame] = head_pos - thorax_pos
        head_in_global[:, ind_frame] = head_pos
        
        # project the head position in the thorax frame using the thorax rotation matrix
        thorax_rot = homogeneous_matrices[:3, :3, thorax_idx, ind_frame]
        head_rot = homogeneous_matrices[:3, :3, head_idx, ind_frame]
        ground_rot = ground_frame[:3, :3] 
        head_in_thorax[:, ind_frame] = thorax_rot.T @ head_in_thorax[:, ind_frame]
        head_in_global[:, ind_frame] = ground_rot.T @ head_in_global[:, ind_frame]
        
        # rotation from ground to thorax
        R_Ground_to_Thorax = ground_rot.T @ thorax_rot
        R_Ground_to_Head = ground_rot.T @ head_rot
        R_thorax_to_head = thorax_rot.T @ head_rot
        R_head_in_head_ref = head_ref.T @ head_rot
        import scipy.spatial.transform
        r_thorax_to_head = scipy.spatial.transform.Rotation.from_matrix(R_thorax_to_head)
        r_ground_to_thorax = scipy.spatial.transform.Rotation.from_matrix(R_Ground_to_Thorax)
        r_ground_to_head = scipy.spatial.transform.Rotation.from_matrix(R_Ground_to_Head)
        r_head_to_head_ref = scipy.spatial.transform.Rotation.from_matrix(R_head_in_head_ref)

        ground_to_thorax_euler[:, ind_frame] = r_ground_to_thorax.as_euler(euler_order, degrees=False)
        ground_to_head_euler[:, ind_frame] = r_ground_to_head.as_euler(euler_order, degrees=False)
        thorax_to_head_euler[:, ind_frame] = r_thorax_to_head.as_euler(euler_order, degrees=False)
        head_to_head_euler[:, ind_frame] = r_head_to_head_ref.as_euler(euler_order, degrees=False)

    if euler_order.lower() == "zyx":
        ind_euler_z = 0
        ind_euler_y = 1
        ind_euler_x = 2
    
    # Create DataFrame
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
    # calculate impact time
    import detect_impact
    impact_frame = detect_impact.from_point_acceleration(speed,frequency=1000 ,first_frame_in_c3d=first_frame)
    speed_at_impact = calculate_speed.speed_at_impact(speed, impact_frame, first_frame = first_frame, frame_to_mean=10)
    df["Impactor_Speed_At_Impact (m/s)"] = speed_at_impact
    df["Impact_Frame"] = impact_frame
    # Export to CSV in the same directory as the input file
    name_csv = Path(filename).with_suffix(".csv")
    df.to_csv(name_csv, index=False)
    print(f"Exported kinematics to {name_csv}")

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