FROM jrei/systemd-ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN printf 'deb http://mirrors.aliyun.com/ubuntu/ jammy main restricted\n' > /etc/apt/sources.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends openssh-server curl mysql-client iproute2 nfs-common \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /var/run/sshd /opt/gameday /var/log/efs \
    && echo 'root:GameDay@2026' | chpasswd \
    && sed -ri 's/^#?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config \
    && sed -ri 's/^#?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config
COPY Server /opt/gameday/Server
COPY server.json /opt/gameday/server.json
COPY gameday.service /etc/systemd/system/gameday.service
COPY var-log-efs.mount /etc/systemd/system/var-log-efs.mount
RUN chmod 0755 /opt/gameday/Server && systemctl enable ssh gameday var-log-efs.mount
VOLUME ["/sys/fs/cgroup"]
STOPSIGNAL SIGRTMIN+3
CMD ["/lib/systemd/systemd"]
