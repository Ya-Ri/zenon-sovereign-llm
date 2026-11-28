# vdesk Fleet — Home Assistant plugin

Working custom integration deployed on HA `2026.11.3`.

- 11 real device-registry entries in area `vdesk fleet`
- 22 sensors: reachability status plus probe latency per node
- Low-frequency polls (5 minutes), tiny HTTP/TCP checks only
- No MQTT broker, no REST command entities, no secrets in YAML
- Config entry is imported from YAML with a minimal `config_flow.py`, avoiding
  the "Can't link device to unknown config entry None" failure

Install `vdesk_fleet/` under `<ha-config>/custom_components/`, append `fleet.yaml`
to `configuration.yaml`, then restart HA once so the loader sees `config_flow.py`.

The Nextcloud AIO probe uses the verified host IPv6 literal because AIO's Apache
publish is IPv6-only on this host. Never expose `:11000` on the WAN.
