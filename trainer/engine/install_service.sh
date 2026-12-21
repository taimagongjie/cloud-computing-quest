#!/usr/bin/env bash
# 通用安装脚本：在 WSL Ubuntu 中注册 gameday-control systemd 服务
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
USER_NAME="$(id -un)"
cat > /etc/systemd/system/gameday-control.service <<UNIT
[Unit]
Description=AWS GameDay us-east-1 Control Plane
After=network.target

[Service]
Type=simple
User=$USER_NAME
Group=$USER_NAME
WorkingDirectory=$ROOT/engine
Environment=PYTHONUNBUFFERED=1
ExecStart=/usr/bin/python3 $ROOT/engine/gameday_server.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now gameday-control
systemctl restart gameday-control
systemctl --no-pager --full status gameday-control | sed -n '1,12p'