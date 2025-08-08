#!/bin/bash

nerdctl login

nerdctl build -t eduardoabach/face-compare-app:latest .

nerdctl push eduardoabach/face-compare-app:latest

#nerdctl run -p 5000:5000 llm-chat-app:latest

kubectl apply -f k8s-face-compare.yaml

kubectl rollout restart deployment/face-compare-deployment
