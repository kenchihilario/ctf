FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* && useradd -m ctf
WORKDIR /home/ctf
COPY vuln entrypoint.sh ./
RUN chmod 555 vuln entrypoint.sh
USER ctf
EXPOSE 1337
CMD ["./entrypoint.sh"]
