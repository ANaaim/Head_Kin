
from scipy import signal
import ezc3d
import numpy as np

def impactor(c3d_file_path, marker_to_use="Imp_R1", filter_data=True, cutoff_frequency=200):
    """
    Calculate the speed of the impactor from a c3d file.

    Parameters:
    c3d_file_path (str): Path to the c3d file.

    Returns:
    float: Speed of the impactor in m/s.
    """

    # Load the c3d file
    c3d = ezc3d.c3d(c3d_file_path)

    # get the unit of the c3d file
    unit = c3d['parameters']['POINT']['UNITS']['value'][0]
    # get the frequency of the c3d file
    frequency = c3d['parameters']['POINT']['RATE']['value'][0]

    if unit == "mm":
        # Convert to meters
        markers = c3d['data']['points'] / 1000.0
    else:
        markers = c3d['data']['points']

    # Extract marker names
    marker_names = c3d['parameters']['POINT']['LABELS']['value']

    # Find the index of the marker to use
    marker_index = marker_names.index(marker_to_use)

    # Extract the data for the specified marker
    marker_data = markers[:3, marker_index, :]  # shape: (3, n_frames)

    # filter with a low-pass Butterworth filter
    nyquist_frequency = 0.5 * frequency
    normal_cutoff = cutoff_frequency / nyquist_frequency
    b, a = signal.butter(4, normal_cutoff, btype='low')
    marker_data_filtered = signal.filtfilt(b, a, marker_data, axis=1)

    # Calculate the speed of the impactor
    speed = np.linalg.norm(np.diff(marker_data, axis=1), axis=0)*frequency  # speed = distance / time, time = 1/frequency
    speed_filtered_pre = np.linalg.norm(np.diff(marker_data_filtered, axis=1), axis=0)*frequency
    speed_filtered_post = signal.filtfilt(b, a, speed) if filter_data else speed
    acceleration = np.gradient(speed_filtered_post)*frequency
    
    displacement = marker_data[:,:-1]
    # Express in the frame with Y up and Z pointing on right
    displacement_correct_frame = np.zeros_like(displacement)
    displacement_correct_frame[0,:] =  displacement[0,:]
    displacement_correct_frame[1,:] =  displacement[2,:]
    displacement_correct_frame[2,:] = -displacement[1,:]

    return displacement_correct_frame,speed,speed_filtered_pre,speed_filtered_post,acceleration

def speed_at_impact(speed, impact_frame,first_frame, frame_to_mean):
    """
    Get the speed of the impactor at the impact frame.

    Parameters:
    speed (np.ndarray): Speed of the impactor over time.
    impact_frame (int): Frame index of the impact.

    Returns:
    float: Speed of the impactor at the impact frame in m/s.
    """
    impact_frame = impact_frame - first_frame
    impact_frame = int(impact_frame)
    if impact_frame < len(speed):
        if impact_frame-frame_to_mean > 0:
            return np.mean(speed[impact_frame-frame_to_mean:impact_frame])
        else:
            return np.mean(speed[0:impact_frame])
    else:
        raise ValueError("Impact frame is out of bounds for the speed array.")
