#!/bin/zsh

# Deploy script for Personal Audio Archiver to my nas

NAS_HOSTNAME="$1"
NAS_USERNAME="$2"

# TIME_STRING=$(date +"%Y%m%d_%H%M%S")
INSTALL_PATH="/volume1/docker-apps/paa"

# Create remote directory
ssh "$NAS_USERNAME@$NAS_HOSTNAME" "mkdir -p ${INSTALL_PATH}"

rsync -avz \
    --exclude=.git \
    --exclude=data \
    --exclude=qobuz_dl \
    --exclude=venv \
    ./ \
    "$NAS_USERNAME@$NAS_HOSTNAME:${INSTALL_PATH}/"
