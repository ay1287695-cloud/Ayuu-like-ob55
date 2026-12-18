"""
================================================
  Ayan Bro | Free Fire Smart Like API (OB56)
  Developer : Ayan Bro
  Telegram  : https://t.me/ayuu_0x
  Engine    : Dual-Key Auto-Detect & Dynamic Quota
================================================
"""

import os
import json
import gzip
import asyncio
import binascii
from typing import Any, Dict, List, Optional, Tuple

import aiohttp
import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from flask import Flask, request, jsonify
from flask_cors import CORS

# Existing 3 protobuf files import kora hocche / Importing existing protobuf files
import like_pb2
import like_count_pb2
import uid_generator_pb2

# SSL warning off kora / Disable insecure request warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ============================================================
#  PART 1 — SETTINGS & VERIFIED OB56 KEY
#  Shob settings ebong porikkhito sothik key
# ============================================================

# Default target likes / Default koyta like lagbe
DEFAULT_TARGET_LIKES = 220

# Verified working AES Key & IV / Garena like packet encrypt korar sothik key
LIKE_KEY = b"4>!?DMF*4U+:T$.4"
LIKE_IV  = b"tru1*eN!tIC.b}j~"

# Release version & user agent / Garena OB56 client identity
RELEASE_VERSION = "OB56"
USER_AGENT = "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_Z01QD Build/PI)"

# Safe worker concurrency / Safe speed jate account ban na hoy
MAX_CONCURRENT_WORKERS = 15


# ============================================================
#  PART 2 — FLASK APP SETUP
#  Server config ebong JSON serial settings
# ============================================================

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
app.config["JSON_AS_ASCII"] = False
if hasattr(app, "json"):
    app.json.sort_keys = False
    app.json.ensure_ascii = False
CORS(app)


# ============================================================
#  PART 3 — CRYPTO & PROTOBUF ENGINE
#  Packet encrypt ebong protobuf bananor functions
# ============================================================

def ayan_aes_encrypt(plaintext: bytes) -> Optional[str]:
    """AES-CBC diye data encrypt kora / Encrypt bytes using AES-CBC"""
    try:
        cipher = AES.new(LIKE_KEY, AES.MODE_CBC, LIKE_IV)
        padded = pad(plaintext, AES.block_size)
        return binascii.hexlify(cipher.encrypt(padded)).decode("utf-8")
    except Exception as e:
        app.logger.error(f"[Crypto Error] Encryption failed: {e}")
        return None


def create_like_protobuf(uid: int, region: str) -> bytes:
    """like_pb2 diye like packet banano / Create like packet using like_pb2"""
    message = like_pb2.like()
    message.uid = int(uid)
    message.region = str(region)
    return message.SerializeToString()


def create_uid_protobuf(uid: int) -> bytes:
    """uid_generator_pb2 diye profile check packet banano / Create info packet"""
    message = uid_generator_pb2.uid_generator()
    if hasattr(message, "saturn_"):
        message.saturn_ = int(uid)
        message.garena = 1
    elif hasattr(message, "krishna_"):
        message.krishna_ = int(uid)
        message.teamXdarks = 1
    else:
        fields = message.DESCRIPTOR.fields
        setattr(message, fields[0].name, int(uid))
        setattr(message, fields[1].name, 1)
    return message.SerializeToString()


def parse_player_info_protobuf(binary_data: bytes) -> Optional[like_count_pb2.Info]:
    """like_count_pb2 diye profile data decode kora / Parse player info response"""
    try:
        info = like_count_pb2.Info()
        info.ParseFromString(binary_data)
        return info
    except Exception as e:
        app.logger.error(f"[Proto Error] Decode failed: {e}")
        return None


# ============================================================
#  PART 4 — TOKEN LOADER
#  Token file theke unique token load kora
# ============================================================

def ayan_load_tokens(server_name: str) -> List[str]:
    """Server onujayi token file pora / Load tokens based on region"""
    srv = server_name.upper()
    if srv == "IND":
        primary = "token_ind.json"
    elif srv in {"BR", "US", "SAC", "NA"}:
        primary = "token_br.json"
    else:
        primary = "token_bd.json"

    candidates = [primary, "token_bd.json", "tokens.json"]
    found_file = None
    for filename in candidates:
        if os.path.exists(filename):
            found_file = filename
            break

    if not found_file:
        app.logger.error(f"[Tokens] File not found for: {server_name}")
        return []

    try:
        with open(found_file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        tokens: List[str] = []
        seen = set()

        if isinstance(raw_data, list):
            for item in raw_data:
                tok = ""
                if isinstance(item, dict):
                    tok = str(item.get("token") or item.get("jwt") or "").strip()
                elif isinstance(item, str):
                    tok = item.strip()
                if tok and tok.startswith("eyJ") and tok not in seen:
                    seen.add(tok)
                    tokens.append(tok)

        return tokens
    except Exception as e:
        app.logger.error(f"[Tokens] Read error {found_file}: {e}")
        return []


def ayan_get_urls(server_name: str) -> Tuple[str, str]:
    """Server onujayi endpoints select kora / Select endpoints by server"""
    srv = server_name.upper()
    if srv == "IND":
        base = "https://client.ind.freefiremobile.com"
    elif srv in {"BR", "US", "SAC", "NA"}:
        base = "https://client.us.freefiremobile.com"
    else:
        base = "https://clientbp.ppmainecoonghj.com"
    return f"{base}/GetPlayerPersonalShow", f"{base}/LikeProfile"


# ============================================================
#  PART 5 — PLAYER PROFILE FETCHER
#  Target player er current like count ana
# ============================================================

def ayan_fetch_player_info(uid: str, server_name: str, token: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Player er current likes check kora / Fetch current player likes"""
    info_url, _ = ayan_get_urls(server_name)
    raw_proto = create_uid_protobuf(int(uid))
    enc_payload = ayan_aes_encrypt(raw_proto)

    if not enc_payload:
        return None, "Packet encryption failed"

    headers = {
        "User-Agent": USER_AGENT,
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
    }

    try:
        resp = requests.post(
            info_url,
            data=bytes.fromhex(enc_payload),
            headers=headers,
            verify=False,
            timeout=8,
        )

        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code}"

        content = resp.content
        if not content:
            return None, "Empty content received"

        # GZIP decompress kora jodi dorkar hoy / Decompress GZIP if compressed
        if content[:2] == b"\x1f\x8b":
            try:
                content = gzip.decompress(content)
            except Exception:
                pass

        proto_obj = parse_player_info_protobuf(content)
        if not proto_obj:
            return None, "Protobuf parse error"

        acc = proto_obj.AccountInfo
        return {
            "uid": int(getattr(acc, "UID", uid)),
            "nickname": str(getattr(acc, "PlayerNickname", "")),
            "likes": int(getattr(acc, "Likes", 0)),
        }, ""

    except Exception as e:
        return None, str(e)


# ============================================================
#  PART 6 — ASYNC DYNAMIC LIKE ENGINE
#  Token 1 theke sequence onujayi like process kora
# ============================================================

async def _send_single_like(
    session: aiohttp.ClientSession,
    url: str,
    raw_data: bytes,
    token: str,
    sem: asyncio.Semaphore,
) -> bool:
    """Ekta token diye like pathano / Send single like request"""
    headers = {
        "User-Agent": USER_AGENT,
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
    }
    async with sem:
        try:
            async with session.post(
                url, data=raw_data, headers=headers, timeout=aiohttp.ClientTimeout(total=5)
            ) as response:
                return response.status == 200
        except Exception:
            return False


async def ayan_process_target_likes(
    uid: str,
    server_name: str,
    target_likes: int,
    tokens: List[str],
    initial_likes: int,
    check_token: str,
) -> Tuple[int, int, bool]:
    """
    Like goal complete na howa porjonto Token 1 theke cholte thakbe
    Run sequentially from Token 1 until target likes are achieved
    """
    _, like_url = ayan_get_urls(server_name)
    like_proto = create_like_protobuf(int(uid), server_name)
    enc_like_hex = ayan_aes_encrypt(like_proto)

    if not enc_like_hex:
        raise RuntimeError("Failed to encrypt like packet")

    like_bytes = bytes.fromhex(enc_like_hex)
    goal_likes = initial_likes + target_likes
    current_likes = initial_likes

    # Token 1 theke start kora / Always start sequence from Token 1
    token_index = 0
    total_tokens = len(tokens)
    tokens_used = 0
    zero_gain_streak = 0

    sem = asyncio.Semaphore(MAX_CONCURRENT_WORKERS)
    connector = aiohttp.TCPConnector(limit=50, ssl=False)

    async with aiohttp.ClientSession(connector=connector) as session:
        # Condition: Target like purna hote hobe / Loop until target likes reached
        while current_likes < goal_likes and token_index < total_tokens:
            still_needed = goal_likes - current_likes

            # Batch size set kora jate token nosto na hoy / Adaptive batch sizing
            if still_needed >= 20:
                batch_size = 20
            elif 10 <= still_needed < 20:
                batch_size = 12
            else:
                batch_size = still_needed

            batch = tokens[token_index : token_index + batch_size]
            if not batch:
                break

            token_index += len(batch)
            tokens_used += len(batch)

            # Concurrent requests pathano / Send batch concurrently
            tasks = [
                _send_single_like(session, like_url, like_bytes, tok, sem)
                for tok in batch
            ]
            await asyncio.gather(*tasks, return_exceptions=True)

            # Server theke actual likes check kora / Verify real like increment
            updated_info, _ = ayan_fetch_player_info(uid, server_name, check_token)

            if updated_info:
                new_likes = updated_info["likes"]
                if new_likes > current_likes:
                    zero_gain_streak = 0
                    current_likes = new_likes
                else:
                    zero_gain_streak += 1
            else:
                zero_gain_streak += 1

            # Target complete hole sathe sathe stop / Stop immediately when goal reached
            if current_likes >= goal_likes:
                break

            # Limit protection: 3 batch e kono like na barle stop / Stop if player limit reached
            if zero_gain_streak >= 3:
                app.logger.warning("[Protection] Daily like limit reached. Stopping.")
                break

    actual_given = max(0, current_likes - initial_likes)
    is_completed = current_likes >= goal_likes
    return current_likes, tokens_used, is_completed


# ============================================================
#  PART 7 — ROUTES & CONTROLLER
#  User request handle kora ebong response dewa
# ============================================================

@app.route("/", methods=["GET"])
def home():
    """Health check endpoint / API status check"""
    return jsonify({
        "status": "🟢 online",
        "service": "Free Fire Smart Like API",
        "version": RELEASE_VERSION,
        "endpoint": "/like?uid=TARGET_UID&server_name=BD&count=220",
    }), 200


@app.route("/like", methods=["GET"])
def handle_like_request():
    """Main like request handle kora / Handle target like request"""
    uid = (request.args.get("uid") or "").strip()
    server_name = (
        request.args.get("server_name")
        or request.args.get("region")
        or "BD"
    ).strip().upper()

    # Target likes count set kora / Set target likes amount
    try:
        target_likes = int(
            request.args.get("count")
            or request.args.get("likes")
            or DEFAULT_TARGET_LIKES
        )
        if target_likes <= 0:
            target_likes = DEFAULT_TARGET_LIKES
    except ValueError:
        target_likes = DEFAULT_TARGET_LIKES

    if not uid or not uid.isdigit() or not server_name:
        return jsonify({
            "status": "❌ error",
            "message": "Valid numeric UID and server_name are required.",
        }), 400

    # Token load kora / Load fresh tokens from file
    tokens = ayan_load_tokens(server_name)
    if not tokens:
        return jsonify({
            "status": "❌ error",
            "message": f"No tokens found for server: {server_name}.",
        }), 500

    # Active token diye initial info check / Check initial profile with active token
    initial_info = None
    check_error = ""
    active_token = tokens[0]

    for test_token in tokens[:5]:
        info, err = ayan_fetch_player_info(uid, server_name, test_token)
        if info:
            initial_info = info
            active_token = test_token
            break
        check_error = err

    if not initial_info:
        return jsonify({
            "status": "❌ error",
            "message": f"Initial profile check failed ({check_error}). Check UID or tokens.",
        }), 500

    initial_likes = initial_info["likes"]
    player_nickname = initial_info["nickname"]

    # Dynamic like processing shuru / Start like sequence from Token 1
    final_likes, tokens_used, is_completed = asyncio.run(
        ayan_process_target_likes(
            uid=uid,
            server_name=server_name,
            target_likes=target_likes,
            tokens=tokens,
            initial_likes=initial_likes,
            check_token=active_token,
        )
    )

    likes_given = max(0, final_likes - initial_likes)

    # Shudhu info ebong status success response / Clean response with no credits
    return jsonify({
        "status": "✅ success" if likes_given > 0 else "❌ failed",
        "UID": int(uid),
        "PlayerNickname": player_nickname,
        "Region": server_name,
        "TargetLikesRequested": target_likes,
        "LikesbeforeCommand": initial_likes,
        "LikesafterCommand": final_likes,
        "LikesGivenByAPI": likes_given,
        "TokensUsed": tokens_used,
        "TokensPreserved": max(0, len(tokens) - tokens_used),
        "CompletionStatus": "Completed (Target Reached)" if is_completed else "Partial / Tokens Exhausted",
    }), 200


# ============================================================
#  ENTRY POINT
#  Script start korar main block
# ============================================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)