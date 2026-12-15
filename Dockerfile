# CLEAR-AF container image.
#
#   docker build -t clearaf .
#   docker run --rm -u "$(id -u):$(id -g)" -v "$PWD":/data clearaf \
#       --ms MS.tiff --af AF.tiff --out-ts out/TS.tiff --out-qc out/QC.tiff
#
# Two stages: the builder has a C compiler (fastdtw ships no prebuilt wheels),
# the final image only gets the finished wheels, keeping it small.

# --- Stage 1: build wheels ---------------------------------------------------
FROM python:3.12-slim AS builder

RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src
COPY pyproject.toml README.md LICENCE.txt ./
COPY src ./src
RUN pip wheel --no-cache-dir --wheel-dir /wheels .

# --- Stage 2: runtime --------------------------------------------------------
FROM python:3.12-slim

LABEL org.opencontainers.image.title="CLEAR-AF" \
      org.opencontainers.image.description="Adaptive per-pixel autofluorescence subtraction for cyclic multiplexed immunofluorescence (cMIF)." \
      org.opencontainers.image.source="https://github.com/antoranzlab/CLEAR-AF" \
      org.opencontainers.image.licenses="LicenseRef-KU-Leuven-Academic" \
      org.opencontainers.image.vendor="KU Leuven"

COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl && rm -rf /wheels

COPY LICENCE.txt /licenses/CLEAR-AF-LICENCE.txt

# Mount your images at /data. Pass `-u "$(id -u):$(id -g)"` to docker run so
# the output files are owned by you rather than root.
WORKDIR /data

ENTRYPOINT ["clearaf"]
CMD ["--help"]
