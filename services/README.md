# CNC Pi services

Read from the operating Raspberry Pi 5 on December 2, 2026 (Pacific). The host runs Debian 12 Bookworm on ARM64, Linux `6.1.0-rpi7-rpi-2712`, CNCjs 1.14.0 and Node.js 24.22.3. The five systemd units captured here were enabled and active. The original ChiliPeppr serial-port-json-server 1.96 init script was installed, disabled and inactive.

| Service | Connection |
| --- | --- |
| CNCjs | `cncjs-https.service` serves HTTPS on 8000 and forwards to `cncjs.service` on loopback 8001. The service user has supplementary `dialout` access. |
| Webcam capture | `cncjs-webcam.service` runs µStreamer on loopback 8003 with an Innomaker U20CAM-1080p-S1 camera. It requests hardware JPEG encoding at 1280 × 720 and 15 fps. |
| Webcam access | `cncjs-webcam-https.service` serves HTTPS on 8002 and forwards to the token-checking Node proxy on loopback 8004. The proxy requests the loopback MJPEG stream. Both TLS front ends use the `cncjs-shop` TCP Wrappers access rules. |

## Files and dependencies

- `etc/` and `opt/` mirror the corresponding absolute paths on the Pi. The `etc/hosts.allow.cncjs` file contains the two CNC service rules from `/etc/hosts.allow`. On restoration, merge those rules above broader rules. Preserve other services’ entries.
- `cncrc-public-fields.json` contains the shareable keys from `/var/lib/cncjs/.cncrc`. The complete live file also contains the private signing secret and user records. A replacement installation needs its own secret and authenticated account before starting the LAN proxy. Protect the completed file with owner `cncjs` and mode 0600.
- The stunnel files reference the local certificate under `/etc/cncjs`. The systemd units supply its private key from `/etc/cncjs/server.key`. The webcam proxy takes a private stream token from `/etc/cncjs/webcam-token` via systemd credentials. Keep those two inputs root-owned with mode 0600. Set the CNCjs webcam widget URL to `https://<shop-host>:8002/live/<private-token>/stream`.
- The locked Node dependency tree is in `opt/cncjs/app/package-lock.json`. Use the supplied `package.json` and lockfile with `npm ci` for ARM64 and the captured Node version. The Pi runs Node from `/opt/cncjs/bin/node`. System packages include stunnel4 `3:5.68-2+deb12u1`, libwrap0 `7.6.q-32`, ustreamer `4.9-1+b1` and v4l-utils `1.22.1-5+b2`.
- `cncjs-1.14.0-ox-flow-control.patch` is the exact difference between the stock installed-package driver and the driver on the Pi. It enables XON/XOFF for the OX FTDI serial adapter via either its stable device link or its resolved Linux device path. On a replacement host, apply it from `/opt/cncjs/app/node_modules/cncjs` with `patch -p1 < /path/to/cncjs-1.14.0-ox-flow-control.patch`. The stable FTDI identity is specific to this OX. Use 115200 baud with hardware flow control off.
- The historical init script in `etc/init.d/` starts the original ChiliPeppr serial bridge. CNCjs currently owns the controller’s serial port.

The live service files, proxy script and npm files were compared by SHA-256 during capture. Applying the driver patch to the unmodified 1.14.0 package reproduced the Pi driver’s SHA-256. To check the installed driver, run `sha256sum -c /path/to/cncjs-driver.sha256` on the Pi.
