# Hermes s6-overlay Container Supervision

## Architecture at a Glance

```
/init                                  ← PID 1 (s6-overlay v3.2.3.0)
├── cont-init.d                        ← oneshot setup, runs as root
│   ├── 01-hermes-setup                ← docker/stage2-hook.sh
│   │   ├── UID/GID remap
│   │   ├── chown /opt/data
│   │   ├── chown /opt/data/profiles (every boot)
│   │   ├── seed .env / config.yaml / SOUL.md
│   │   └── skills_sync.py
│   └── 02-reconcile-profiles          ← hermes_cli.container_boot
│       ├── chown /run/service (hermes-writable for runtime register)
│       └── walk $HERMES_HOME/profiles/<name>/gateway_state.json
│           → recreate /run/service/gateway-<name>/
├── s6-svscan                         ← supervises all services
│   ├── dashboard                     ← static (always runs if enabled)
│   ├── gateway-default               ← per-profile (one per profile)
│   ├── gateway-<profile-name>        ← ...
│   └── user-program                  ← the user's CMD
└── finish                            ← runs on shutdown
```

## When to Use This Reference

- Adding or removing a static service in the Hermes Docker image (something that should be supervised at every container start, like the dashboard)
- Diagnosing why a per-profile gateway isn't starting, restarting, or surviving `docker restart`
- Understanding why the container's CMD is `/opt/hermes/docker/main-wrapper.sh` and how leading-dash args reach the user's program
- Modifying `cont-init.d` boot scripts (UID remap, volume seeding, profile reconciliation)

## Key Files

| Path | Purpose |
|------|---------|
| `docker/Dockerfile` | Image build, installs s6-overlay |
| `docker/rootfs/` | Cont-init scripts, service definitions |
| `docker/stage2-hook.sh` | Main initialization logic |
| `hermes_cli/container_boot.py` | Profile reconciliation at boot |

## Adding a Static Service

1. Create a service directory: `docker/rootfs/etc/s6-overlay/s6-rc.d/my-service/`
2. Add `type: longrun` + `run` script
3. Add dependency to the top-level bundle
4. Rebuild image
