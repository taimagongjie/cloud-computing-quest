FROM alpine:3.21
WORKDIR /app
COPY index.html /app/index.html
RUN echo "built-by=docker-lab" > /app/build-info.txt
EXPOSE 8080
CMD ["sh", "-c", "cat /app/index.html && sleep 600"]
