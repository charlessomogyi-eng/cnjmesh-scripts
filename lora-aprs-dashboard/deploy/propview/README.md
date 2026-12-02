# PropView as a service on cnjmesh3

Runs the existing checkout in `~/APRS-PropView` (user `somog`) so the existing
config and database in `~/.local/share/aprs-propview/` keep being used. This is
deliberately not the project's `scripts/install_linux.sh`, which copies the code
to `/opt`, runs apt, and starts from a fresh `config.toml`.

`Restart=always` restarts it 10 s after any exit; `enable` starts it at boot.

Install (Dec 2 2026): copy `aprs-propview.service` to `/etc/systemd/system/`,
then `sudo systemctl daemon-reload && sudo systemctl enable --now aprs-propview`.
Logs: `journalctl -u aprs-propview -n 50 --no-pager`.
