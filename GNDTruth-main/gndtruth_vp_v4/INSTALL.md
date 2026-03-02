# GNDTruth v5 — Server Installation Guide

This guide walks you through installing GNDTruth on a **bare-metal Ubuntu server**
with an NVIDIA GPU, so that users on your campus can reach it via a friendly URL
(e.g. `http://gndtruth.local`).

---

## 1. Prerequisites

| Item | Minimum | Recommended |
|------|---------|-------------|
| OS | Ubuntu 22.04 LTS | Ubuntu 24.04 LTS |
| RAM | 16 GB | 32 GB+ |
| GPU VRAM (for Mistral 7B) | 8 GB | 12 GB+ |
| Disk | 40 GB free | 100 GB+ |
| Network | Campus LAN | Campus LAN |

---

## 2. Update the system

```bash
sudo apt update && sudo apt upgrade -y
sudo reboot
```

---

## 3. Install NVIDIA drivers

```bash
# Install the recommended driver (Ubuntu will pick the right version)
sudo ubuntu-drivers autoinstall
sudo reboot

# Verify the GPU is visible
nvidia-smi
```

You should see a table listing your GPU, driver version, and CUDA version.

---

## 4. Install Docker Engine

```bash
# Add Docker's official GPG key and repository
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Allow your user to run Docker without sudo
sudo usermod -aG docker $USER
newgrp docker

# Verify
docker --version
docker compose version
```

---

## 5. Install the NVIDIA Container Toolkit (GPU inside Docker)

```bash
# Add NVIDIA's container toolkit repository
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt update
sudo apt install -y nvidia-container-toolkit

# Configure Docker to use the NVIDIA runtime
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Verify GPU is accessible inside Docker
docker run --rm --gpus all nvidia/cuda:12.3.0-base-ubuntu22.04 nvidia-smi
```

---

## 6. Copy the project to the server

From your development machine:

```bash
scp -r /path/to/gndtruth_vp_v4  youruser@server-ip:~/gndtruth
```

Or clone/copy however you prefer (USB, git, rsync, etc.).

---

## 7. Create the environment file

```bash
cd ~/gndtruth
cp .env.example .env   # if an example exists, otherwise create it:
nano .env
```

Minimum required contents:

```ini
# JWT secret — change this to a long random string!
JWT_SECRET=replace_this_with_a_very_long_random_secret_string

# Semantic Scholar (free, optional but increases rate limits)
# Get a key at https://www.semanticscholar.org/product/api
SEMANTIC_SCHOLAR_API_KEY=

# Mistral model to use via Ollama
# Options: mistral, mistral:7b-instruct, mistral-nemo, mixtral (needs 48 GB VRAM)
OLLAMA_MODEL=mistral

# Monthly analyses allowed per user (500 = ~17/day, adjust as needed)
MONTHLY_ANALYSIS_LIMIT=500

# Optional: ElevenLabs text-to-speech
ELEVEN_LABS_API_KEY=
```

> **Security tip:** Generate a strong JWT secret with:
> ```bash
> openssl rand -hex 32
> ```

---

## 8. Pull the Mistral model into Ollama

Start Ollama in the background first, then pull the model.
This only needs to be done once — the model is stored in the `ollama_data` Docker volume.

```bash
# Start only the Ollama container
docker compose up -d ollama

# Wait ~30 seconds for Ollama to initialise, then pull the model
# (~4 GB download for mistral:7b-instruct)
docker compose exec ollama ollama pull mistral

# Verify the model is available
docker compose exec ollama ollama list
```

---

## 9. Start the full application

```bash
docker compose up -d --build
```

This builds and starts all five services: `db`, `ollama`, `api`, `ui`, `nginx`.

Check that everything is running:

```bash
docker compose ps
```

All services should show `Up` or `healthy`. You can stream logs with:

```bash
docker compose logs -f
```

---

## 10. Configure a friendly local URL

Choose **one** of the options below based on how much control you have over campus infrastructure.

---

### Option A — `gndtruth.local` via mDNS (simplest, no IT involvement)

This makes the server advertise itself as `gndtruth.local` using multicast DNS.
Works on Linux and macOS out of the box. Windows needs **Bonjour** (installed by
iTunes or the [standalone package](https://support.apple.com/kb/DL999)).

```bash
# Install Avahi on the server
sudo apt install -y avahi-daemon avahi-utils

# Give the machine a hostname
sudo hostnamectl set-hostname gndtruth

# Restart Avahi
sudo systemctl enable avahi-daemon
sudo systemctl start avahi-daemon
```

Users can now visit **`http://gndtruth.local`** from any device on the same subnet.

---

### Option B — Custom name via dnsmasq (campus-wide, no IT involvement)

If you manage the campus Wi-Fi/LAN or want a non-`.local` name
(e.g. `http://gndtruth` or `http://research-tools`):

```bash
sudo apt install -y dnsmasq

# Get the server's IP
ip -4 addr show | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | head -1
# e.g. 192.168.1.50

sudo nano /etc/dnsmasq.conf
```

Add these lines (replace `192.168.1.50` with the actual server IP):

```
# Serve DNS for the local network
interface=eth0                  # change to your interface name (ip link show)
domain-needed
bogus-priv
address=/gndtruth/192.168.1.50
address=/gndtruth.local/192.168.1.50
```

```bash
sudo systemctl enable dnsmasq
sudo systemctl restart dnsmasq
```

Then configure the DHCP server on your router/switch to hand out the server's IP
as the **primary DNS server** for all campus clients.
Users visit **`http://gndtruth`** or **`http://gndtruth.local`**.

---

### Option C — IT-managed campus DNS (most reliable)

Ask your university IT department to add an **A record**:

```
gndtruth.youruni.edu  →  <server IP>
```

Users visit **`http://gndtruth.youruni.edu`**.

No changes to the server are needed for this option.

---

## 11. Open the firewall

```bash
# Allow HTTP traffic from the campus network
sudo ufw allow 80/tcp
sudo ufw enable

# (Optional) allow SSH if not already allowed
sudo ufw allow 22/tcp
```

---

## 12. Verify everything works

1. On the server:
   ```bash
   curl http://localhost/          # should return the Streamlit page HTML
   curl http://localhost/api/      # should return {"service":"GNDTruth API",...}
   ```
2. From another campus machine, open a browser and go to `http://gndtruth.local`
   (or whatever name you configured).
3. Register an account and run a test analysis.

---

## 13. Keep the app running across reboots

```bash
# Create a systemd service so Docker Compose starts on boot
sudo nano /etc/systemd/system/gndtruth.service
```

Paste:

```ini
[Unit]
Description=GNDTruth citation analysis platform
Requires=docker.service
After=docker.service network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/YOUR_USER/gndtruth
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=300

[Install]
WantedBy=multi-user.target
```

Replace `YOUR_USER` with your actual username, then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable gndtruth
sudo systemctl start gndtruth
```

---

## 14. Changing the Mistral model (optional)

| Model | VRAM needed | Notes |
|-------|------------|-------|
| `mistral` (7B) | ~6 GB | Default, fast |
| `mistral-nemo` (12B) | ~10 GB | Better quality |
| `mixtral` (8×7B) | ~48 GB | Best quality, needs multiple GPUs |

To switch:

```bash
# Pull the new model
docker compose exec ollama ollama pull mistral-nemo

# Edit .env
nano .env
# Change: OLLAMA_MODEL=mistral-nemo

# Restart the API container to pick up the new setting
docker compose up -d --no-deps api
```

---

## 15. Useful maintenance commands

```bash
# View live logs
docker compose logs -f

# Restart a single service
docker compose restart api

# Stop everything
docker compose down

# Rebuild after code changes
docker compose up -d --build

# Check GPU usage
nvidia-smi -l 2        # refresh every 2 seconds

# Database shell
docker compose exec db psql -U gndtruth -d gndtruth
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `ollama` container stays `unhealthy` | Wait longer (model files may still be loading). Run `docker compose logs ollama`. |
| Analysis fails with "model not found" | Run `docker compose exec ollama ollama pull mistral` |
| `gndtruth.local` not resolving on Windows | Install [Apple Bonjour](https://support.apple.com/kb/DL999) |
| Port 80 already in use | `sudo lsof -i :80` to find the process, stop it, then `docker compose restart nginx` |
| GPU not detected inside Docker | Confirm `nvidia-ctk` is installed and Docker was restarted after toolkit installation |
