#!/usr/bin/env bash
# Replay a recorded session in tmux: three stacked panes, each sources the ROS
# workspace and has its command typed in but not run (press Enter to run).
#   Top:    SAINT GUI (from <data>/config)
#   Middle: video replay (from the recording folder)
#   Bottom: rosbag play (from the recording folder)
# Edit the paths below, then run: bash replay_data.sh

ROS_SETUP=/home/juan95/research/discovery_grant/saint-2026/saint_software/ros_ws/install/setup.bash
DATA_PATH=/home/juan95/research/discovery_grant/saint-2026/pilot_experiments/test-share-with-students/P1-with-assistance
GUI_SCRIPT=/home/juan95/research/discovery_grant/saint-2026/saint_software/python/Saint-analysis-utils/src/saint_gui/saint_gui_main.py
RECORDING=20261014_175256

CONFIG_DIR="$DATA_PATH/config"
RECORDING_DIR="$DATA_PATH/recordings/$RECORDING"

for p in "$ROS_SETUP" "$GUI_SCRIPT" "$CONFIG_DIR" "$RECORDING_DIR"; do
    if [[ ! -e "$p" ]]; then
        echo "Path not found: $p" >&2
        exit 1
    fi
done

SESSION=replay_data

GUI_PANE="$(tmux new-session -d -P -F '#{pane_id}' -s "$SESSION" -c "$CONFIG_DIR" bash)"
tmux send-keys -t "$GUI_PANE" "source '$ROS_SETUP'" Enter
tmux send-keys -t "$GUI_PANE" "python '$GUI_SCRIPT' ./gui_config.yaml"

VIDEO_PANE="$(tmux split-window -v -P -F '#{pane_id}' -t "$GUI_PANE" -c "$RECORDING_DIR" bash)"
tmux send-keys -t "$VIDEO_PANE" "source '$ROS_SETUP'" Enter
tmux send-keys -t "$VIDEO_PANE" "ros2 run simulation_assisted_navigation_framework video_replay -s ."

BAG_PANE="$(tmux split-window -v -P -F '#{pane_id}' -t "$VIDEO_PANE" -c "$RECORDING_DIR" bash)"
tmux send-keys -t "$BAG_PANE" "source '$ROS_SETUP'" Enter
tmux send-keys -t "$BAG_PANE" "ros2 bag play rosbag --clock 100"

tmux select-layout -t "$SESSION" even-vertical
tmux select-pane -t "$GUI_PANE"
tmux attach -t "$SESSION"
