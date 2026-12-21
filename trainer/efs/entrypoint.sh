#!/bin/bash
set -e
mkdir -p /exports /run/nfs /var/lib/nfs
printf '/exports *(rw,fsid=0,sync,no_subtree_check,no_root_squash,insecure)\n' > /etc/exports
rpcbind
rpc.statd --no-notify || true
mkdir -p /proc/fs/nfsd
mount -t nfsd nfsd /proc/fs/nfsd 2>/dev/null || true
rpc.nfsd 8
rpc.idmapd 2>/dev/null || true
exportfs -rav
exec rpc.mountd -F
