# 默认 CPU 版 PyTorch（镜像更小、不依赖宿主机 NVIDIA 驱动）。
# 若要在容器内用 GPU，请改用 NVIDIA 官方 CUDA 基础镜像并自行调整 torch 安装方式。
FROM python:3.11-slim-bookworm

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# 先装 CPU 版 torch，再装其余依赖（避免 requirements 里 CUDA 版 torch 体积过大）
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir ultralytics \
    && sed '/^torch/d;/^torchvision/d;/^torchaudio/d' requirements.txt > /tmp/req-no-torch.txt \
    && pip install --no-cache-dir -r /tmp/req-no-torch.txt

COPY app ./app

EXPOSE 8000
ENV DEVICE=cpu
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
