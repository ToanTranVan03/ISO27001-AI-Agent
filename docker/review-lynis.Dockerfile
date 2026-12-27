FROM iso-a8-live-lab:v2
USER root
RUN apt-get update && apt-get install -y --no-install-recommends lynis=3.0.8-1.1 procps
