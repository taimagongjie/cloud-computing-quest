#!/usr/bin/env bash
# 安装并启动 gameday-control（WSL systemd）。开源版：路径与用户自动推导。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
USER_NAME="$(whoami)"
GROUP_NAME="$(id -gn)"
cat > /etc/systemd/system/gameday-control.service <<UNIT
[Unit]
Description=AWS GameDay us-east-1 Control Plane
After=network.target

[Service]
Type=simple
User=${USER_NAME}
Group=${GROUP_NAME}
WorkingDirectory=${ROOT}/engine
Environment=PYTHONUNBUFFERED=1
Environment="PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/mnt/c/Windows/system32:/mnt/c/Program Files/Docker/Docker/resources/bin"
ExecStart=/usr/bin/python3 ${ROOT}/engine/gameday_server.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable gameday-control
if [ "${GAMEDAY_FORCE_RESTART:-0}" = "1" ] || ! systemctl is-active --quiet gameday-control; then
  systemctl restart gameday-control
  echo "[install] gameday-control 已启动/重启"
else
  echo "[install] gameday-control 已在运行：跳过重启（重启会清空本地 AWS API 里你搭的赛题资源）"
  echo "[install] 需要强制重启请用：GAMEDAY_FORCE_RESTART=1 bash install_service.sh"
fi
systemctl --no-pager --full status gameday-control | sed -n '1,12p'
