#!/usr/bin/env bash

# Define your server commands here
SERVER1_CMD="cd client && npm run dev -- -p 1313"
SERVER2_CMD="cd server && uvicorn app.main:app --host 0.0.0.0 --port 1314"

# 1. Split the current pane right (creates right pane) and run Server 1
tmux split-window -h
tmux send-keys "$SERVER1_CMD" C-m

# 2. Split the newly focused right pane vertically (creates bottom-right pane) and run Server 2
tmux split-window -v
tmux send-keys "$SERVER2_CMD" C-m

# 3. Return focus to your original left pane
tmux select-pane -L
