# Sublime Text for Linux in an X server of its own, for tools/live_test.py.
# Built and run by tools/linux_live_test.sh.
FROM ubuntu:24.04

ARG BUILD=4215
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ca-certificates curl xz-utils python3 xvfb xdotool openbox imagemagick \
      libgtk-3-0t64 fonts-dejavu-core dbus-x11 \
 && rm -rf /var/lib/apt/lists/*
RUN arch="$(dpkg --print-architecture | sed 's/amd64/x64/')" \
 && curl -fsSL "https://download.sublimetext.com/sublime_text_build_${BUILD}_${arch}.tar.xz" \
    | tar -xJ -C /opt

RUN useradd --create-home tutor
USER tutor
# A window manager with no key bindings of its own, so every key reaches
# Sublime Text
COPY --chown=tutor rc.xml /home/tutor/.config/openbox/rc.xml
COPY --chown=tutor run.sh /home/tutor/run.sh
ENV DISPLAY=:99
WORKDIR /home/tutor
ENTRYPOINT ["/bin/bash", "/home/tutor/run.sh"]
