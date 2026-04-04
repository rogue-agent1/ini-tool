# ini

INI config file toolkit — parse, query, set, diff, convert.

## Usage

```bash
python3 ini.py parse config.ini --json
python3 ini.py get config.ini server.port
python3 ini.py set config.ini server.port 9090
python3 ini.py del config.ini database.pool
python3 ini.py diff config.ini config.prod.ini
python3 ini.py to-json config.ini
python3 ini.py from-json config.json -o config.ini
python3 ini.py sections config.ini
```

## Features

- Parse with section and key-value support
- Dot notation for section.key access
- Get/set/delete operations
- Diff two INI files
- JSON conversion (both directions)
- Section listing with key counts
- Comment handling (# and ;)
- Zero dependencies
