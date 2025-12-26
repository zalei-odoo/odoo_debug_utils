# Odoo Debug Utils: Dual Logging (File + Console)

This developer utility module enables simultaneous logging to both the **log file** and the **system console** (stdout).

By default, Odoo logs to *either* a file *or* the console, not both. This module fixes that limitation, allowing you to use VSCode's integrated terminal for debugging while keeping a persistent log history in a file.

## 🛠 How it Works
Upon initialization, the module checks if Odoo is configured to write to a log file (`FileHandler`). If detected, it automatically attaches a `StreamHandler` to the root logger, duplicating all log output to the console.

## 📦 Setup & Usage

### 1. Installation
Ensure the `odoo_debug_utils` folder is in your `addons_path`.

### 2. Configuration (launch.json)
To enable console logging immediately at server start (before database loading), add the module to the `--load` argument in your VSCode launch configuration:

"args": [
"--config=/path/to/odoo.conf",
"--load=base,web,console_debug",
"--dev=xml"
]

### 3. Odoo Config
Keep your `odoo.conf` pointing to a file as usual:
logfile = /var/log/odoo/odoo-server.log

**Result:** Logs will now appear in your VSCode terminal **AND** be written to `/var/log/odoo/odoo-server.log`.
