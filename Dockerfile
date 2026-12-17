FROM python:3.14-slim

ARG VIBE_VERSION
RUN test -n "$VIBE_VERSION" && \
    apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git tini && \
    rm -rf /var/lib/apt/lists/* && \
    useradd --uid 10001 --create-home --home-dir /home/lab --shell /bin/bash lab && \
    mkdir -p /opt/lab /data && chown -R 10001:10001 /opt/lab /data /home/lab

# uv installs Vibe into an isolated tool environment. Version is supplied explicitly.
ADD --chmod=755 https://astral.sh/uv/install.sh /tmp/uv-install.sh
RUN /tmp/uv-install.sh && rm /tmp/uv-install.sh
ENV PATH="/home/lab/.local/bin:/home/lab/.local/share/uv/tools/mistral-vibe/bin:/usr/local/bin:/usr/bin:/bin"
RUN uv tool install --python 3.14 "mistral-vibe==${VIBE_VERSION}"

COPY --chown=10001:10001 lab/ /opt/lab/
RUN chmod 0755 /opt/lab/bin/lab /opt/lab/entrypoint.sh && \
    mkdir -p /data/workspace /data/state /data/logs /data/reports /data/vibe && \
    chown -R 10001:10001 /data

USER 10001:10001
ENV HOME=/home/lab
WORKDIR /data
ENTRYPOINT ["/opt/lab/entrypoint.sh"]
CMD ["serve"]
