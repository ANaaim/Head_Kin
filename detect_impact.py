
import matplotlib.pyplot as plt
import numpy as np
def from_head_to_head_flexion(head_to_head_flexion,first_frame_in_c3d):
    # # lets find at the beginning of the trial the first time the head move 
    #calculate the gradient of the head_to_head_flexion
    # filter the head_to_head_flexion with a low pass filter
    from scipy import signal
    cutoff_frequency = 100  # Hz
    # get the frequency of the head_to_head_flexion
    frequency = 1000  # Hz
    # design a low-pass filter
    b, a = signal.butter(4, cutoff_frequency / (frequency / 2), btype='low')
    # apply the filter to the head_to_head_flexion
    head_to_head_flexion_filtered = signal.filtfilt(b, a, head_to_head_flexion)
    gradient = np.gradient(head_to_head_flexion_filtered)
    # find the first time the gradient is above a threshold percentage of the max gradient
    threshold = 0.01 * np.max(np.abs(gradient))
    impact_time_index = np.where(np.abs(gradient) > threshold)[0][0]
    impact_frame = impact_time_index
    # print(f"Impact time index: {impact_time_index}, Impact frame: {impact_frame}")  
    # # plot it 
    # plt.figure()
    # plt.subplot(2, 1, 1)
    # plt.plot(head_to_head_flexion)
    # plt.plot(head_to_head_flexion_filtered)
    # # plot the impact time on the graph
    # plt.axvline(x=impact_time_index, color='r', linestyle='--', label='Impact Time')
    # plt.legend()
    # plt.title("Head to Head Flexion")
    # plt.subplot(2, 1, 2)
    # plt.plot(gradient)
    # plt.axvline(x=impact_time_index, color='r', linestyle='--', label='Impact Time')
    # plt.legend()
    # plt.title("Gradient of Head to Head Flexion")
    # plt.show()
    
    return impact_frame + first_frame_in_c3d

def from_point_acceleration(point_speed,frequency,first_frame_in_c3d):
    # lets find at the beginning of the trial the first time the head move 
    #calculate the gradient of the point_acceleration
    # filter the point_acceleration with a low pass filter
    from scipy import signal
    cutoff_frequency = 100  # Hz
    # get the frequency of the point_acceleration

    # design a low-pass filter
    b, a = signal.butter(4, cutoff_frequency / (frequency / 2), btype='low')
    # apply the filter to the point_acceleration
    point_acceleration_filtered = signal.filtfilt(b, a, point_speed)
    gradient = np.gradient(point_acceleration_filtered)
    # find the first time the gradient is below a threshold percentage of the max gradient
    threshold = 0.2 * np.max(np.abs(gradient))
    threshold = -threshold
    print(f"Threshold: {threshold}, Max Gradient: {np.max(np.abs(gradient))}")
    impact_time_index = np.where(gradient < threshold)[0]
    impact_frame = impact_time_index
    # check if 100 frames the speed should be at least 75% of the value at the impact time index else we take the next impact time index
    for index in impact_time_index:
        if np.max(point_speed[index+20:index + 100]) < 0.75 * point_speed[index]:
            impact_frame = index
            break

    return impact_frame + first_frame_in_c3d
    