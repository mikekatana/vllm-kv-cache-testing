# Use Python 3.10-slim for stability
FROM python:3.10-slim

# 1. Install System Dependencies
# FIXED: Added 'libnuma-dev' which is required for vLLM CPU compilation
RUN apt-get update && apt-get install -y \
    git \
    gcc \
    g++ \
    cmake \
    libtcmalloc-minimal4 \
    curl \
    ninja-build \
    libnuma-dev \
    && rm -rf /var/lib/apt/lists/*

# 2. Set CPU Environment Variables
ENV VLLM_TARGET_DEVICE=cpu
ENV OMP_NUM_THREADS=8
ENV LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libtcmalloc_minimal.so.4

# 3. Upgrade Pip
RUN pip install --no-cache-dir --upgrade pip

# 4. Install Build Prerequisites
RUN pip install --no-cache-dir \
    "setuptools>=61.0.0" \
    "wheel" \
    "packaging" \
    "ninja" \
    "setuptools_scm>=8" \
    "numpy"

# 5. Clone vLLM
WORKDIR /app
RUN git clone https://github.com/vllm-project/vllm.git
WORKDIR /app/vllm

# 6. Install vLLM + Dependencies
# - VLLM_TARGET_DEVICE=cpu forces CPU compilation
# - --extra-index-url allows pip to find the correct torch-cpu version
RUN VLLM_TARGET_DEVICE=cpu pip install --no-cache-dir . \
    --extra-index-url https://download.pytorch.org/whl/cpu

# 7. Install Runtime Dependencies
RUN pip install --no-cache-dir boto3 requests

# 8. Create directory for NFS mount
RUN mkdir -p /mnt/nfs_storage

# 9. Entrypoint
EXPOSE 8000
ENTRYPOINT ["vllm", "serve"]
