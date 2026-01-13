# Requirements
Needs Docker Runtime to be installed
Needs Docker Build components
Needs Docker Compose V2 Plugin installed
Python3 >3.10
Local Docker Registry

--> The Image supports CPU and GPUs

# How to run
First Build the Image

sudo docker build -f Dockerfile .

Second Bring Up the Cluster from the Compose File

sudo docker compose up --build

# How to Generate Load

Run the python3 vllm-cache-nfs.py Script
