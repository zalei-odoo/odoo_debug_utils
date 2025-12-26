# Odoo Developer Toolkit

[![Odoo Versions](https://img.shields.io/badge/Odoo-16.0%20|%2017.0%20|%2018.0%20|%2019.0-purple)](https://www.odoo.com)
[![License: LGPL-3](https://img.shields.io/badge/License-LGPL_v3-blue.svg)](https://www.gnu.org/licenses/lgpl-3.0)

A collection of essential utility modules for Odoo developers aimed at simplifying debugging, API monitoring, and wizard management.

## 📦 Modules Included

### 1. Controller Logger (`controller_logger`)
**Advanced Incoming HTTP Request Logging.**

This module overrides `ir.http` to log incoming requests *before* they hit the controller logic. It captures headers, body (JSON/Raw), and generates a ready-to-use **cURL command** for easy reproduction in Postman.

*   **Key Features:**
    *   Logs Method, URL, Content-Type, and Odoo params.
    *   **Auto-generates cURL commands** (Copy-paste to Postman).
    *   Safe logging: handles binary data and large payloads gracefully.
    *   Compatible with Odoo 16+ (handles `request.params` differences automatically).

### 2. Request Monkey Patch Logger (`request_logger`)
**Low-level Outgoing HTTP Logger.**

A lightweight module that monkey-patches the Python `requests` library. It logs all *outgoing* HTTP requests made by the Odoo server (e.g., to external APIs, shipping carriers, payment gateways).

*   **Key Features:**
    *   Logs outgoing request details (URL, Headers, Body) and the corresponding Response.
    *   Truncates large payloads to prevent log file bloating.
    *   Works globally for the entire Odoo instance immediately after installation.

### 3. Wizard Execute (`wizard_execute`)
**Wizard Execution Helper.**

A utility module designed to simplify the programmatic execution of Odoo Wizards (Transient Models). It helps in automating tasks that typically require a wizard interface.

---

## 🚀 Installation

1.  **Clone the repository** into your Odoo `custom_addons` path:
    ```
    git clone https://github.com/zalei-odoo/odoo-dev-tools.git
    ```

2.  **Add the path** to your `odoo.conf`:
    ```
    addons_path = /path/to/odoo/addons,/path/to/odoo-dev-tools
    ```

3.  **Update App List & Install**:
    *   Go to **Apps** in Odoo.
    *   Click "Update Apps List".
    *   Search for "Logger" or "Wizard" and install the module you need.

## ⚠️ Important Notes

*   **Performance:** `controller_logger` and `request_logger` write detailed information to the logs (`INFO` level). It is **recommended to use them primarily in Development/Staging environments**. In Production, use with caution or ensure your log rotation is configured, as high-traffic servers will generate large log files.
*   **Security:** Be aware that logging full request bodies may expose sensitive data (like passwords or tokens) in your log files if they are passed in the request body.

## 🤝 Contribution

Contributions are welcome!
1.  Fork the repository.
2.  Create your feature branch (`git checkout -b feature/NewTool`).
3.  Commit your changes.
4.  Push to the branch and open a Pull Request.

## 📄 License

This project is licensed under the LGPL-3 License.

---
**Author:** [Zalei](https://github.com/zalei-odoo)
