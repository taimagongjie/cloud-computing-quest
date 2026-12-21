FROM alpine:3.21 AS builder
WORKDIR /src
RUN printf '#!/bin/sh\necho "multi-stage-ok"\n' > /src/run.sh \
    && chmod +x /src/run.sh \
    && echo "stage1-only-artifact" > /stage1-only
FROM alpine:3.21
WORKDIR /app
COPY --from=builder /src/run.sh /app/run.sh
CMD ["/app/run.sh"]
