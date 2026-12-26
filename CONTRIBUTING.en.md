# Contributing

[繁體中文](CONTRIBUTING.md) | **English**

## Reporting a problem

Fill in the form under [Issues](https://github.com/laqian2/RandomEncounters/issues/new/choose). If there was an error, include that part of `logs/latest.log`.

## Building

You need JDK 25 and Maven.

```
mvn package
```

The result is `target/RandomEncounters.jar`.

## Where things are

| Path | Contents |
| --- | --- |
| `src/main/java/me/qian2/encounters/` | The code |
| `src/main/java/me/qian2/encounters/api/` | For other plugins |
| `src/main/java/me/qian2/shared/` | Shared by all four Random plugins. The master copy is in [RandomEvents](https://github.com/laqian2/RandomEvents). Do not edit it here, run `bash .github/shared.sh` to take the newest |
| `src/main/resources/` | Default settings |
| `dev/parts.py` | Makes `parts.yml`. Change prop shapes here |
| `dev/render.py` | Draws props as coloured blocks |
| `dev/list.py` | Makes the encounter list |
| `dev/real/` | Fake players for a test server only. **Never use it on a real server** |
| `release/` | Read by the updater. Please do not edit by hand |

## Before you change things

- Use only what both Paper and Spigot have. There is no platform-specific code yet. If some is needed, keep it in one file.
- Never place or break blocks. Spawn entities through `Scene.spawn` so they are tagged, not saved, and cleaned up.
- Do not use `locateNearestStructure`. It can freeze the server for over a second. Use `Rumors` to find structures.
- Write new text as "Chinese | English".
- Contributions are licensed under [GPL v3](LICENSE).
- Documents come in Chinese and English pairs. Change both.
