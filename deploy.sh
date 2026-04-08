#!/bin/bash
# Deploy Sightline to a cloud server
#
# Prerequisites:
#   1. A server (DigitalOcean, AWS, etc.) with Docker installed
#   2. SSH access to the server
#
# Usage:
#   ./deploy.sh user@your-server-ip
#
# This script:
#   1. Copies the project to the server
#   2. Builds the Docker image
#   3. Starts the container
#   4. Sightline runs on https://your-server-ip:8443

set -e

if [ -z "$1" ]; then
    echo "Usage: ./deploy.sh user@server-ip"
    echo ""
    echo "Example: ./deploy.sh root@164.90.xxx.xxx"
    echo ""
    echo "Or run locally with Docker:"
    echo "  docker-compose up --build -d"
    exit 1
fi

SERVER=$1
echo "Deploying Sightline to $SERVER..."

# Sync files to server (excluding large files)
echo "Uploading files..."
rsync -avz --exclude '__pycache__' --exclude '*.pyc' --exclude 'datasets/' \
    --exclude 'runs/' --exclude '.git' --exclude '*.pt' \
    --exclude 'data/' \
    ./ $SERVER:/opt/sightline/

# Copy the parking spot model if it exists
if [ -f parking_spot.pt ]; then
    echo "Uploading parking spot model..."
    rsync -avz parking_spot.pt $SERVER:/opt/sightline/
fi

# Build and start on the server
echo "Building and starting on server..."
ssh $SERVER "cd /opt/sightline && docker-compose up --build -d"

echo ""
echo "Deployed! Sightline is running at:"
echo "  https://$SERVER:8443"
echo ""
echo "View logs:"
echo "  ssh $SERVER 'docker logs -f sightline'"
