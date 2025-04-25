SESSION=simulation

tmux has-session -t $SESSION 2>/dev/null
if [ "$?" -eq 1 ] ; then
	# Setup a window for roscore and git related stuff
	tmux -2 new-session -d -s $SESSION
	# 1. Create and layout desired panes
	tmux select-layout even-vertical
	tmux split-window -v
	tmux select-pane -t 1
	tmux split-window -h
	# 2. Populate created panes
  tmux send-keys -t 0 ". devel/setup.bash" C-m
	tmux send-keys -t 0 "roscore" C-m
  tmux send-keys -t 1 ". devel/setup.bash" C-m
  tmux send-keys -t 1 "sleep 5" C-m
	tmux send-keys -t 1 "roslaunch easymile_ez10_tools rqt.launch" C-m
  tmux send-keys -t 2 ". devel/setup.bash" C-m
  tmux send-keys -t 2 "sleep 5" C-m
	tmux send-keys -t 2 "roslaunch easymile_ez10_tools rviz.launch" C-m

	# Setup the operator pane
	tmux new-window -t $SESSION:2 -n 'operator'
	# 1. Create and layout desired panes
	tmux select-layout main-horizontal
	tmux split-window -v
	# 2. Populate created panes
  tmux send-keys -t 0 ". devel/setup.bash" C-m
	tmux send-keys -t 0 C-m "roslaunch easymile_ez10_gazebo multi_shuttle.launch"
  tmux send-keys -t 1 ". devel/setup.bash" C-m

	# Set default window
	tmux select-window -t $SESSION:2
fi

# Attach to session
tmux -2 attach-session -t $SESSION
