"""Constants for the W-Hi inverter integration."""

DOMAIN = "whi_inverter"
CONF_SLAVE = "slave"
DEFAULT_PORT = 502
DEFAULT_SLAVE = 1
DEFAULT_SCAN_INTERVAL = 10
MIN_SCAN_INTERVAL = 5
# Holding registers read on each poll (0..30) and in diagnostics (0..60).
POLL_COUNT = 31
DUMP_COUNT = 61
