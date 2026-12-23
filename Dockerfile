# Option A: Container for Google Cloud Run Jobs + Cloud Scheduler
# Requires a standard billed GCP project (not Starter Tier sandbox).
FROM node:22-bookworm-slim

RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    ffmpeg python3 python3-pip chromium ca-certificates \
    libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
    libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2 \
 && rm -rf /var/lib/apt/lists/*

ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium
ENV REMOTION_CHROME_EXECUTABLE=/usr/bin/chromium

WORKDIR /app
COPY requirements.txt ./
RUN pip3 install --break-system-packages --no-cache-dir -r requirements.txt

COPY episodes/ep01-golf-dimples/package*.json ./episodes/ep01-golf-dimples/
RUN cd episodes/ep01-golf-dimples && npm ci --no-audit --no-fund || npm install --no-audit --no-fund

COPY . .
CMD ["bash", "scripts/run_daily.sh"]
