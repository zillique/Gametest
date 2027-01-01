#!/bin/bash
# Prepare la machine a carte (Colab T4, Python 3.13). A lancer dans le dossier de tout.py
set -e; cd "$(dirname "$0")"; tar xzf paquet.tgz; pip install -q bpy==5.3.1 numpy==2.6.0 scipy pillow
mkdir -p n; cd n; npm init -y > /dev/null; npm i playwright 2>&1 | tail -1; npx playwright install --with-deps chromium 2>&1 | tail -2; apt-get install -y libvulkan1 vulkan-tools libegl1 libgles2 ffmpeg > /dev/null 2>&1
mkdir -p /usr/share/vulkan/icd.d /usr/share/glvnd/egl_vendor.d
echo '{"file_format_version":"1.0.1","ICD":{"library_path":"/usr/lib64-nvidia/libEGL_nvidia.so.0","api_version":"1.4.312"}}' > /usr/share/vulkan/icd.d/nvidia_icd.json
echo '{"file_format_version":"1.0.0","ICD":{"library_path":"/usr/lib64-nvidia/libEGL_nvidia.so.0"}}' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json
LD_LIBRARY_PATH=/usr/lib64-nvidia VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json vulkaninfo --summary 2>&1 | grep -i "devicename\|error" | head; node --version; nproc; echo pret
