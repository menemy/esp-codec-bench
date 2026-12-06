# SPDX-License-Identifier: Apache-2.0
FROM debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e
WORKDIR /build
# The pinned base records the Debian and security snapshots used to generate it.
RUN awk '/^Types: deb$/ {print "Types: deb deb-src"; next} \
         /^# http:\/\/snapshot.debian.org\/archive\// {snapshot=$2; next} \
         /^URIs:/ {if (!snapshot) exit 1; print "URIs: " snapshot; print "Check-Valid-Until: no"; snapshot=""; next} \
         {print}' /etc/apt/sources.list.d/debian.sources > /tmp/bench.sources \
    && mv /tmp/bench.sources /etc/apt/sources.list.d/debian.sources \
    && apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl git libaom-dev libvpx-dev libx265-dev nasm pkg-config python3 xz-utils \
    && mkdir codec-sources && cd codec-sources \
    && apt-get source --download-only libaom-dev libvpx-dev libx265-dev \
    && rm -rf /var/lib/apt/lists/*
# Full history is required for x264's embedded r3222 revision string.
RUN git init -q x264 \
    && cd x264 && git remote add origin https://github.com/mirror/x264.git && git fetch origin b35605ace3ddf7c1a5d67a2eb553f034aef41d55 \
    && git checkout --detach FETCH_HEAD \
    && git update-ref refs/remotes/origin/master HEAD \
    && test "$(git rev-list --count HEAD)" = 3222 \
    && ./configure --prefix=/usr/local --enable-static --disable-cli --disable-opencl \
    && grep -Fx '#define X264_VERSION " r3222 b35605a"' x264_config.h \
    && make -j4 && make install && make distclean
RUN curl --fail --location --retry 3 https://ffmpeg.org/releases/ffmpeg-9.0.2.tar.xz -o ffmpeg.tar.xz \
    && echo '8c3850283eb25fa026482078a04051e0be17347b09ef81a0849bec15a96e002e  ffmpeg.tar.xz' | sha256sum -c - \
    && tar xf ffmpeg.tar.xz && cd ffmpeg-9.0.2 \
    && ./configure --prefix=/usr/local --enable-gpl --enable-libx264 --enable-libvpx --enable-libx265 --enable-libaom --disable-autodetect --disable-doc --disable-debug \
    && make -j4 && make install && cd .. && rm -rf ffmpeg-9.0.2
WORKDIR /bench
RUN ffmpeg -hide_banner -encoders > /tmp/encoders \
    && for encoder in libx264 libvpx libvpx-vp9 libx265 libaom-av1 mpeg4 mpeg2video mpeg1video mjpeg; do \
        awk -v name="$encoder" '$2 == name {found=1} END {exit !found}' /tmp/encoders || exit 1; \
    done && rm /tmp/encoders
