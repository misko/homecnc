# OX controller tools

Run these commands from a shop-network computer with Node.js 18 or newer and npm. They use the authenticated CNCjs server on the Pi and the TinyG serial port already open in its interface. The recorded target is the FTDI adapter DN00W958, TinyG board 5X0850-TMH, hardware v8, firmware build 450.06. The client dependency matches the Socket.IO version previously used with this server.

## Connect

Open the TinyG port in CNCjs at 115200 baud. Stop the spindle, finish any active job, and leave jogging and other command senders idle. Run the following from this directory in Bash. The certificate path assumes the repository's references directory is adjacent to tools.

```bash
npm ci --ignore-scripts
export CNCJS_URL='https://192.168.1.185:8000'
export CNCJS_USER='shop'
export NODE_EXTRA_CA_CERTS="$PWD/../references/grblpi5-cncjs.crt"
read -rsp 'CNCjs password: ' CNCJS_PASSWORD && echo
export CNCJS_PASSWORD
node ox-controller.cjs status
```

The password prompt keeps the value out of shell history. Alternatively, point `CNCJS_PASSWORD_FILE` at a file outside the checkout containing only the password and readable only by its owner. That variable takes precedence over `CNCJS_PASSWORD`. The bundled certificate has SHA-256 fingerprint `21:98:53:E6:5B:B6:AE:7A:45:09:09:1F:CD:2D:E3:85:78:4D:DA:73:F2:9A:78:E5:85:75:DC:11:08:0D:0B:97`. If the Pi certificate has changed, verify the replacement directly on the Pi before using it.

## Read the board

`status` reads the board identity, motor mapping, power modes, timeout, motor polarities and live driver enables (`pwr`). To save a fresh snapshot to a new local file, use the following command. It only prints the filename after a successful capture.

```bash
capture=$(mktemp "${TMPDIR:-/tmp}/ox-settings.XXXXXXXX.json")
if node ox-controller.cjs snapshot > "$capture"; then
  printf '%s\n' "$capture"
else
  rm -f "$capture"
fi
```

The JSON matches the archived capture format. It contains 21 setting groups, including axes, motors, spindle PWM and work offsets. The `status_report` object contains the fields enabled in TinyG's status report and their values when read. Offsets and positions are specific to that setup. The snapshot is a record for comparison.

## Apply the recorded motor configuration

These commands are for this OX. Before changing a setting, stay at the machine, physically disable the spindle, ensure the tool and gantry are clear and stationary, and have everyone pause jogging and sending jobs. Keep CNCjs connected. Run only the command for the setting you intend to restore.

| Command | Changes |
| --- | --- |
| `node ox-controller.cjs apply-cycle-power` | Sets all four motor power modes to 2 (powered during a cycle) and the shared idle timeout to 900 seconds. Refuses to enable a disabled motor. |
| `node ox-controller.cjs apply-y-direction` | Sets the paired Y polarities to motor 1 = 0, motor 2 = 1. The accepted starting pair for a change is 1/0. Sends both settings together. |
| `node ox-controller.cjs apply-x-direction` | Sets the X polarity on motor 3 from 1 to 0, provided the Y pair is already 0/1 and Z polarity is 1. |

Each command checks that motors 1 and 2 map to Y, motor 3 to X, and motor 4 to Z. If the requested state is already present, the command reports `changed: false`. Before a write, it verifies eight seconds of idle observations, spindle off, zero velocity, empty planner, unchanged motor settings and an idle CNCjs workflow. It then sends the settings and reads every monitored motor field back from the board. The tool sends no jog, home, spindle or flash commands. The checks cannot prevent another operator sending commands concurrently.

After an interrupted write, run `status` and check both Y polarities before jogging. After a direction change, check a small jog with the spindle disabled and re-establish work zero before cutting. This OX has no homing switches. If an axis moves while its driver is unpowered, set work zero again.

When finished, run `unset CNCJS_PASSWORD CNCJS_PASSWORD_FILE` in the shell that supplied the credentials.
