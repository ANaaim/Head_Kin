from create_model_head import model_creation_from_measured_data
from pathlib import Path
import kinematics


# Load the static trial
list_subjects_to_process = ["S5"]
for subject in list_subjects_to_process:
    # find in the Data folder the static trial for the subject
    folder = Path(f"Data\{subject}")
    # Find the static and dynamic trials in the folder ("static" in the name and "pdr_sa" in the name)
    static_files = list(folder.glob("*static*.c3d"))
    dynamic_files = list(folder.glob("*pdr_sa*.c3d"))
    if not static_files:
        print(f"No static file found for subject {subject} in folder {folder}")
        continue
    if len(static_files) > 1:
        print(f"Multiple static files found for subject {subject} in folder {folder}, using the first one.")
    else:
        static_trial_path = static_files[0]
    print(f"Found static files for subject {subject}: {static_trial_path}")

    # put the biomod file in the same folder as the static trial
    biomod_filename = static_trial_path.parent / f"Head_{subject}"
    
    # Creation of the model from the static trial. 
    model_creation_from_measured_data(static_trial_path, model_name=str(biomod_filename), 
                                    animate_model=False)
    for dynamic_file in dynamic_files:
        print(f"Processing dynamic file {dynamic_file} for subject {subject}")
        kinematics.main(str(dynamic_file),  str(biomod_filename)+".bioMod",plot_figures=True,show=False)


