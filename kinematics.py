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

    ## EXTRACTION OF THE IMPACTOR SPEED at impact
    # Calculate the speed of the impactor
    displacement,speed, speed_filtered_pre, speed_filtered_post,acceleration = calculate_speed.impactor(filename, marker_to_use="Imp_R1")   
    # calculate impact time
    impact_frame = detect_impact.from_point_acceleration(speed,frequency=1000 ,first_frame_in_c3d=first_frame)
    speed_at_impact = calculate_speed.speed_at_impact(speed, impact_frame, first_frame = first_frame, frame_to_mean=10)
    dict_speed = {"speed": speed,
                "speed_filtered_pre": speed_filtered_pre,
                "speed_filtered_post": speed_filtered_post,
                "speed_at_impact": speed_at_impact,
                "impact_frame": impact_frame,
                "displacement": displacement,
                "acceleration": acceleration}

    export_csv.export_csv(filename,dict_kinematics,dict_speed, first_frame, last_frame,euler_order)
    
    if plot_figures:
        import plot_figure
        plot_figure.plot_figure(filename,dict_kinematics,dict_speed, first_frame, last_frame,euler_order)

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