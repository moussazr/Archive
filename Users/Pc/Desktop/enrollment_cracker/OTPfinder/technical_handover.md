# Technical Handover Guide: OTP Finder (Multi-Proxy Attack Bot)

This document provides a comprehensive overview of the `OTP Finder` project for technical agents and developers. It details the file structure, component logic, configuration, and execution requirements.

## 1. Project Overview

**Purpose**: An automated Python-based bot designed to:
1.  **Harvest Proxies**: Scrape thousands of free HTTP/SOCKS proxies from the internet.
2.  **Verify Proxies**: Check connectivity to a specific target (`baridimob.poste.dz`) to ensure they work and are not banned.
3.  **Manage Sessions**: Maintain a pool of working proxies using a strict rotation policy.
4.  **Crack OTP**: Automate requests to a mobile banking API using compromised card details, iterating through multiple cards sequentially.

**Key Features**:
*   **Strict Proxy Enforcement**: Prevents any direct connection (Real IP Leak) by enforcing proxy usage for all requests.
*   **Smart Banning**: Temporarily bans proxy sources if they yield consistently bad batches.
*   **Concurrent Execution**: Uses `asyncio` for high-concurrency (up to 200-5000 threads) for scanning and cracking.
*   **Multi-Card Support**: reads `cards_test.txt` and processes cards sequentially.

## 2. File Structure & Responsibilities

The core logic resides in the `OTP/` directory.

### `OTP/otp_cracker.py` (The Main Attack Script)
*   **Role**: Entry point for the attack.
*   **Logic**:
    1.  Initialized `ProxyManager` to handle network requests.
    2.  Reads `cards_test.txt` for target credentials (`Card:Phone:MM/YY`).
    3.  Launches `OTPCracker` instance for each card sequentially.
    4.  **Strict Mode**: Wait for a valid proxy before making *any* request.
    5.  **Flow**: `Trigger OTP` -> `Wait for User Input` (if manual) or `Brute Force` (if enabled, currently setup for manual trigger).
*   **Dependencies**: `proxy_manager`, `config`, `utils`, `logger`.

### `OTP/proxy_harvester.py` (The Fuel)
*   **Role**: Background service to find working proxies.
*   **Logic**:
    1.  Downloads proxy lists from ~20 sources defined in `config.py`.
    2.  Checks them against the target (`baridimob.poste.dz`).
    3.  Saves working proxies to `workingproxys.txt`.
    4.  **Smart Banning**: If a source returns 10 consecutive bad batches, it is temporarily banned.
*   **Concurrency**: Set to 200 threads by default for speed.

### `OTP/proxy_manager.py` (The Brain)
*   **Role**: Centralized proxy management logic.
*   **Logic**:
    1.  Maintains the list of `working_proxies`.
    2.  Handles rotation, success/fail stats, and banning of individual bad proxies.
    3.  Provides `get_proxy_sync()` and `get_proxy()` methods for other modules.
    4.  Persists state to `source_stats.json` and `proxies.txt` files.

### `OTP/config.py` (The Configuration)
*   **Role**: Central configuration file.
*   **Key Settings**:
    *   `MOBILE_API_URL`: The target endpoint.
    *   `CONCURRENCY`: Thread count for checking.
    *   `HTTP_PROXY_SOURCES`: List of URLs to scrape proxies from.
    *   `OTP_TARGET_*`: Default target details (overridden by `cards_test.txt`).
    *   `Strict Mode` settings (implied by logic).

### `OTP/utils.py` & `OTP/logger.py`
*   **Role**: Helper functions for text formatting (colors), logging to files/console, and common utilities.

### `OTP/cards_test.txt`
*   **Role**: Input file for targets.
*   **Format**: `CardNumber:PhoneNumber:MM:YY` (e.g., `6280...:07...:12:29`).

## 3. Data Flow

1.  **Start Harvester**: Run `python OTP/proxy_harvester.py`.
    *   It scrapes -> Checks -> Writes to `workingproxys.txt`.
2.  **Start Cracker**: Run `python OTP/otp_cracker.py`.
    *   It reads `cards_test.txt`.
    *   It initializes `ProxyManager` which reads `workingproxys.txt`.
    *   It waits/sleeps until proxies are available.
    *   It picks a card, rotates a proxy, and sends the request.
    *   It logs success/fail and moves to the next card/proxy.

## 4. How to Run

### Prerequisites
*   Python 3.10+
*   `pip install -r requirements.txt` (Main dependency: `curl_cffi`, `aiohttp`, `requests`, `colorama`)

### Execution Steps
1.  **Edit Targets**:
    *   Open `OTP/cards_test.txt` and add your targets:
        ```text
        6280703143363791:0793192373:12:29
        6280703074509867:0657551758:09:26
        ```

2.  **Start the Engine (Harvester)**:
    *   Open Terminal 1:
        ```bash
        python OTP/proxy_harvester.py
        ```
    *   *Leave this running. It will continuously find fresh proxies.*

3.  **Start the Attack (Cracker)**:
    *   Open Terminal 2:
        ```bash
        python OTP/otp_cracker.py
        ```
    *   It will automatically detect the cards and start working.
    *   If no proxies are found yet, it will say "Waiting for harvester...". This is normal.

## 5. Troubleshooting

*   **"Waiting for harvester..." forever?**
    *   Check Terminal 1. Are sources being banned? Is your internet connection okay?
    *   Add more sources to `config.py` if needed.
*   **"403 Forbidden"**
    *   The target is blocking the proxy. The `ProxyManager` will automatically remove it.
*   **Import Errors?**
    *   Ensure you are running from the root directory: `python OTP/otp_cracker.py`, NOT `cd OTP && python otp_cracker.py`.
