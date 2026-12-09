"""
This example shows how to create a personalized kinematic model from a C3D file containing a static trial.
Here, we generate a simple lower-body model with only a trunk segment.
The marker position and names are taken from Maldonado & al., 2018 (https://hal.science/hal-01841355/)
"""

import os

import numpy as np
from biobuddy import (
    Axis,
    BiomechanicalModel,
    C3dData,
    Marker,
    Mesh,
    Segment,
    SegmentCoordinateSystem,
    Translations,
    Rotations,
    DeLevaTable,
    Sex,
    SegmentName,
    ViewAs,
    SegmentCoordinateSystemUtils,
    RotoTransMatrix,
)
from pathlib import Path


def model_creation_from_measured_data(static_trial_path: Path, model_name: str, 
                                      animate_model: bool = True):

    static_trial = C3dData(str(static_trial_path))
    output_model_filepath = f"{model_name}.bioMod"
    # Generate the personalized kinematic model
    reduced_model = BiomechanicalModel()
    reduced_model.add_segment(Segment(name="Ground"))
    
    ## define a Ground segment based on the orientation of the thorax () + getting the global positoin of head in this frame
    reduced_model.add_segment(
        Segment(
            name="Thorax",
            parent_name="Ground",
            translations=Translations.XYZ,
            rotations=Rotations.XYZ,
            segment_coordinate_system=SegmentCoordinateSystem(
                origin=SegmentCoordinateSystemUtils.mean_markers(["Shoulder_R", "Shoulder_L"]),
                first_axis=Axis(
                    name=Axis.Name.Z,
                    start="Shoulder_L",
                    end="Shoulder_R"),
                second_axis=Axis(name=Axis.Name.X, start="T1", end=SegmentCoordinateSystemUtils.mean_markers(["Shoulder_R", "Shoulder_L"])),
                axis_to_keep=Axis.Name.Z, 
            ),
            mesh=Mesh(("Shoulder_R", "Shoulder_L", "T1"), is_local=False),
        ))
    
    reduced_model.segments["Thorax"].add_marker(Marker("Thorax_L", is_technical=True, is_anatomical=True))
    reduced_model.segments["Thorax"].add_marker(Marker("Thorax_B", is_technical=True, is_anatomical=True))
    reduced_model.segments["Thorax"].add_marker(Marker("Thorax_R", is_technical=True, is_anatomical=True))
    reduced_model.segments["Thorax"].add_marker(Marker("Thorax_M", is_technical=True, is_anatomical=True))

    

    reduced_model.add_segment(
        Segment(
            name="Head",
            parent_name="Thorax",
            translations=Translations.XYZ,
            rotations=Rotations.ZYX,
            segment_coordinate_system=SegmentCoordinateSystem(
                origin=SegmentCoordinateSystemUtils.mean_markers(["Tete_ER", "Tete_EL"]),
                first_axis=Axis(
                        name=Axis.Name.Y,
                        start=SegmentCoordinateSystemUtils.mean_markers(["Tete_ER", "Tete_EL"]),
                    end="Tete_Top"),
                second_axis=Axis(name=Axis.Name.Z, start="Tete_EL", end="Tete_ER"),
                axis_to_keep=Axis.Name.Z,
            ),
            mesh=Mesh(("Tete_ER", "Tete_EL", "Tete_ER"), is_local=False),
        ))
    
    reduced_model.segments["Head"].add_marker(Marker("Tete_ER", is_technical=True, is_anatomical=True))
    reduced_model.segments["Head"].add_marker(Marker("Tete_EL", is_technical=True, is_anatomical=True))
    reduced_model.segments["Head"].add_marker(Marker("Tete_Top", is_technical=True, is_anatomical=True))
    # Put the model together, print it and print it to a bioMod file
    model_real = reduced_model.to_real(static_trial)
    model_real.to_biomod(output_model_filepath)

    if animate_model:
        model_real.animate(view_as=ViewAs.BIORBD, model_path=output_model_filepath)


    return model_real


# def main():

#     # Load the static trial
#     static_trial = C3dData(f".\Data\static_S4.c3d")
#     print("Creating the model from measured data...")
#     model_creation_from_measured_data(static_trial, model_name="Head_S4", ind_point_to_add=list(range(13, 23)))


if __name__ == "__main__":
    main()
