# Sublime Text for Linux in an X server of its own, for tools/live_test.py.
# Built and run by tools/linux_live_test.sh.
FROM ubuntu:24.04

ARG BUILD=4215
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ca-certificates curl xz-utils python3 xvfb xdotool scrot \
      libgtk-3-0t64 fonts-dejavu-core \
 && arch="$(dpkg --print-architecture | sed 's/amd64/x64/')" \
 && curl -fsSL "https://download.sublimetext.com/sublime_text_build_${BUILD}_${arch}.tar.xz" \
    | tar -xJ -C /opt \
 # Sublime Text draws without OpenGL, prints nothing and needs no PostScript:
 # leave out what the X server and GTK pull in for those (about 300 MB)
 && dpkg --remove --force-depends libllvm20 mesa-libgallium libgs10 libgs-common \
      poppler-data fonts-urw-base35 libspectre1 \
 && rm -rf /var/lib/apt/lists/* /usr/share/doc /usr/share/man

RUN useradd --create-home tutor
USER tutor
COPY --chown=tutor run.sh /home/tutor/run.sh
ENV DISPLAY=:99
WORKDIR /home/tutor
ENTRYPOINT ["/bin/bash", "/home/tutor/run.sh"]
