import numpy as np

# EULER ORDER  if "zyx" intrinsic rotation, if "ZYX" extrinsic rotation
def from_IK_q(q_recons,model,euler_order):
    name_dofs = [model.nameDof()[i].to_string() for i in range(model.nbQ())]
    dict_dof = {}
    for ind,name in enumerate(name_dofs):
        dict_dof[name] = ind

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
    head_in_thorax_trans = np.zeros((3, nb_frames))
    head_in_global_trans = np.zeros((3, nb_frames))
    head_idx = dict_seg["Head"]
    thorax_idx = dict_seg["Thorax"]
    ground_frame = np.zeros((4,4))
    ground_frame[0,0] = 1.0
    ground_frame[1,2] = -1.0
    ground_frame[2,1] = 1.0
    ground_frame[3,3] = 1.0

    thorax_in_ground_rot = np.zeros((3, nb_frames))
    head_in_ground_rot = np.zeros((3, nb_frames))
    head_in_thorax_rot = np.zeros((3, nb_frames))
    head_in_head_rot = np.zeros((3, nb_frames))

    for ind_frame in range(nb_frames):
        head_pos = homogeneous_matrices[:3, 3, head_idx, ind_frame]
        thorax_pos = homogeneous_matrices[:3, 3, thorax_idx, ind_frame]
        if ind_frame ==0:
            head_ref = homogeneous_matrices[:3, :3, head_idx, 0]
        
        head_in_thorax_trans[:, ind_frame] = head_pos - thorax_pos
        head_in_global_trans[:, ind_frame] = head_pos
        
        # project the head position in the thorax frame using the thorax rotation matrix
        thorax_rot = homogeneous_matrices[:3, :3, thorax_idx, ind_frame]
        head_rot = homogeneous_matrices[:3, :3, head_idx, ind_frame]
        ground_rot = ground_frame[:3, :3] 
        head_in_thorax_trans[:, ind_frame] = thorax_rot.T @ head_in_thorax_trans[:, ind_frame]
        head_in_global_trans[:, ind_frame] = ground_rot.T @ head_in_global_trans[:, ind_frame]
        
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

        thorax_in_ground_rot[:, ind_frame] = r_ground_to_thorax.as_euler(euler_order, degrees=False)
        head_in_ground_rot[:, ind_frame] = r_ground_to_head.as_euler(euler_order, degrees=False)
        head_in_thorax_rot[:, ind_frame] = r_thorax_to_head.as_euler(euler_order, degrees=False)
        head_in_head_rot[:, ind_frame] = r_head_to_head_ref.as_euler(euler_order, degrees=False)
    # export eveything in a dictionary
    dict_export = {}
    dict_export["head_rot_z"] = head_rot_z
    dict_export["head_rot_y"] = head_rot_y
    dict_export["head_rot_x"] = head_rot_x
    dict_export["head_in_thorax_trans"] = head_in_thorax_trans
    dict_export["head_in_global_trans"] = head_in_global_trans
    dict_export["thorax_in_ground_rot"] = thorax_in_ground_rot
    dict_export["head_in_ground_rot"] = head_in_ground_rot
    dict_export["head_in_thorax_rot"] = head_in_thorax_rot
    dict_export["head_in_head_rot"] = head_in_head_rot

    return dict_export