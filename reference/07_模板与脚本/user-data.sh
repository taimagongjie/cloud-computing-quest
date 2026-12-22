#!/bin/bash -xe
# AWS EC2 User-Data: install memcached, download server & conf.toml, run server
sleep 30
yum -y install wget memcached
systemctl start memcached
systemctl enable memcached
wget https://cstorfs.s3.cn-northwest-1.amazonaws.com.cn/skills/server -O /root/server
wget https://cstorfs.s3.cn-northwest-1.amazonaws.com.cn/skills/conf.toml -O /root/conf.toml
chmod a+x /root/server
cd /root
/root/server
