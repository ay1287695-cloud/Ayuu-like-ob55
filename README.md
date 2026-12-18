# ⚡ Free Fire Smart Like API (OB56)

<p align="center">
  <img src="https://cdn.phototourl.com/anon/2026-12-18-012972f6-b83e-4bb5-ac09-6bffc85c28b5.png" width="130" alt="Ayan Bro Logo">
</p>

<h1 align="center">🔥 FREE FIRE SMART LIKE API 🔥</h1>

<p align="center">
  ⚡ <b>Ultra Fast & Safe Async Like API Using Flask + AES + Native Protobuf</b> ⚡
</p>

<p align="center">
  <a href="https://t.me/ayuu_0x">
    <img src="https://img.shields.io/badge/Telegram-@ayuu__0x-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white">
  </a>
  <a href="https://github.com/ay1287695-cloud">
    <img src="https://img.shields.io/badge/GitHub-Profile-181717?style=for-the-badge&logo=github&logoColor=white">
  </a>
  <img src="https://img.shields.io/badge/Garena-OB56_Ready-FF5722?style=for-the-badge&logo=fire&logoColor=white">
  <img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge">
</p>

---

## ✨ Features

- ⚡ **Ultra-Fast Async Engine:** Powered by `aiohttp` connection pooling and balanced worker semaphores.
- 🎯 **Dynamic Like Quota System:** Token count != Like count. Keeps sending until target verified likes are achieved on Garena's server.
- 🔄 **Sequential Token 1 Reset:** Automatically resets and begins from **Token 1 (Index 0)** for every new Target UID.
- 🛑 **Automatic Immediate Stop:** Ceases execution instantly when the target goal is met, leaving thousands of remaining tokens untouched.
- 🛡️ **Anti-Ban Safeguards:** Token deduplication, fresh sessions, and safe concurrency to protect bot tokens.
- 🔐 **OB56 AES-128-CBC Encryption:** Uses verified OB56 keys for packet serialization.
- 📦 **Protobuf Native Compatibility:** Seamlessly integrates with `like_pb2.py`, `like_count_pb2.py`, and `uid_generator_pb2.py`.
- 🌍 **Multi-Region Support:** Built for BD, IND, BR, US, SAC, NA, and other game clusters.

---

## 🌍 Supported Regions

| Region Name | Server Code | Token File |
|:---|:---:|:---|
| **Bangladesh** | `BD` | `token_bd.json` |
| **India** | `IND` | `token_ind.json` |
| **Brazil** | `BR` | `token_br.json` |
| **United States** | `US` | `token_br.json` |
| **North America** | `NA` | `token_br.json` |
| **SAC** | `SAC` | `token_br.json` |

---

## 📂 Project Structure

```bash
project/
│
├── app.py                  # Main API Server
├── like_pb2.py             # Like Protobuf Schema
├── like_count_pb2.py       # Player Count Schema
├── uid_generator_pb2.py    # UID Generator Schema
│
├── token_bd.json           # BD Server Tokens (Auto Loaded)
├── token_ind.json          # IND Server Tokens
├── token_br.json           # US/BR Server Tokens
│
├── requirements.txt        # Package Dependencies
├── logo.png                # Repository Logo
└── README.md               # Documentation