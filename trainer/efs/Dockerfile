FROM alpine:3.21
RUN apk add --no-cache nfs-utils bash
COPY entrypoint.sh /entrypoint.sh
RUN chmod 0755 /entrypoint.sh && mkdir -p /exports
VOLUME ["/exports"]
EXPOSE 2049
ENTRYPOINT ["/entrypoint.sh"]
