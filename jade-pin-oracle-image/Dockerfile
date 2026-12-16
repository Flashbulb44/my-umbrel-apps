# syntax=docker/dockerfile:1.21@sha256:27f9262d43452075f3c410287a2c43f5ef1bf7ec2bb06e8c9eeb1b8d453087bc
#
# Jade blind PIN oracle for umbrelOS, built from one reviewed commit of
# hobbesd/SimpleJadePinServer. Every update needs a new review: change
# SOURCE_COMMIT, SHA256SUMS and the patch only after that review.

ARG PYTHON_IMAGE=python:3.12-alpine@sha256:bc21b0346f531d55bcf3759f1f03df668fa0f0ba6bb1f5fa50f395f9dd680ea7
ARG SOURCE_COMMIT=4ee0e8a1389ca052f15c49305bd5946d9682f98a

# --- 1. Fetch the reviewed commit, check every file, apply our patch -------
FROM ${PYTHON_IMAGE} AS source
ARG SOURCE_COMMIT
ADD --keep-git-dir=false https://github.com/hobbesd/SimpleJadePinServer.git#${SOURCE_COMMIT} /src
COPY SHA256SUMS fail-closed-key.patch apply_patch.py /build/
WORKDIR /src
# Stops the build if any file differs from what was reviewed, then
# applies the patch and checks the patched file is exactly the reviewed one.
RUN sha256sum -c /build/SHA256SUMS \
 && python3 -I /build/apply_patch.py /build/fail-closed-key.patch SimpleJadePinServer.py \
 && echo "58ce0e817967128c722c98edf0ebf1b0ef0e6c56822fbd5df48f922fa466edc3  SimpleJadePinServer.py" | sha256sum -c -

# --- 2. Runtime image --------------------------------------------------------
FROM ${PYTHON_IMAGE}
ARG SOURCE_COMMIT

# umbrelOS creates app data folders owned by 1000:1000
RUN addgroup -S -g 1000 jade \
 && adduser -S -D -H -u 1000 -G jade -s /sbin/nologin jade

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# pip is only needed to install; it is removed so the image ships without it
COPY --from=source /src/requirements.txt /app/
RUN pip install --no-cache-dir --require-hashes -r requirements.txt \
 && pip uninstall -y pip

COPY --from=source /src/SimpleJadePinServer.py /src/index.html /src/oracle_qr.html \
     /src/jade-codec.js /src/app.js /src/oracle_qr.js /src/qrcode.js \
     /src/html5-qrcode.min.js /src/apple-touch-icon.png /src/favicon.png \
     /src/LICENSE /app/
COPY --from=source /src/LICENSES /app/LICENSES

# No key material in the image: key_data is mounted from the Umbrel at runtime
USER 1000:1000
EXPOSE 4443
ENTRYPOINT ["python3", "/app/SimpleJadePinServer.py"]
# TLS ends at umbrelOS; the container is only reachable through its proxy
CMD ["--no-tls"]

LABEL org.opencontainers.image.source="https://github.com/hobbesd/SimpleJadePinServer" \
      org.opencontainers.image.revision="${SOURCE_COMMIT}" \
      org.opencontainers.image.licenses="MIT AND Apache-2.0 AND BSD-2-Clause-Patent"
