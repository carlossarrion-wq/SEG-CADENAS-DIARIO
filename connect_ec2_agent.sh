#!/bin/bash

# Script to connect to EC2 instance and run the agent

# SSH connection details
SSH_KEY="~/.ssh/ec2_new_key"
EC2_USER="ec2-user"
EC2_HOST="18.202.140.248"

# Connect to EC2 and execute commands interactively
ssh -t -i "$SSH_KEY" "$EC2_USER@$EC2_HOST" "cd /home/ec2-user/AGENTE_CONSULTA_ITERATIVO && source venv/bin/activate && python3 src/agent/main.py --app sap --username thomas"
