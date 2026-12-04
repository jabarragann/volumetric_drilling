# Replaying recorded data

1. Install the Python repositories listed in [python.vcs](https://github.com/jabarragann/volumetric_drilling/blob/main/vcs/python.vcs).
2. Download the data.
3. In the downloaded data, edit `config/gui_config.yaml` and set these fields to your local paths:
   - `saint_config.saint_root`
   - `script_paths.nrrd_to_adf_script`
   - `script_paths.update_seg_nrrd_script`
   - `script_paths.create_saint_config_script`
4. Set the paths at the top of `scripts/tmux/replay_data.sh` and run it: `bash scripts/tmux/replay_data.sh`.
5. Launch the GUI by pressing Enter in the top pane.
6. In the GUI, set **experiment output** to the data folder, then click **Create Launch && Registration Files** and **Create TF Config**.
7. Click **Run SAINT**.
