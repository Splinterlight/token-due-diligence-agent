"""Direct Solana RPC reads for mint-authority checks.

Uses the public mainnet RPC with a short failover list. Parses the SPL
Token Mint account layout (82 bytes) to read mint authority and freeze
authority straight from chain state -- no third-party indexer involved.
"""
from __future__ import annotations

import base64
import struct

import requests

RPC_ENDPOINTS = [
    "https://api.mainnet-beta.solana.com",
    "https://solana-rpc.publicnode.com",
    "https://solana.api.onfinality.io/public",
]

_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    pad = len(data) - len(data.lstrip(b"\x00"))
    return "1" * pad + out


class SolanaRpcError(Exception):
    pass


def _get_account_info(rpc_url: str, address: str, timeout: int) -> dict | None:
    resp = requests.post(
        rpc_url,
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getAccountInfo",
            "params": [address, {"encoding": "base64"}],
        },
        timeout=timeout,
    )
    payload = resp.json()
    if "error" in payload:
        raise SolanaRpcError(
            f"{rpc_url} returned {payload['error'].get('message')}"
        )
    return payload.get("result", {}).get("value")


def get_mint_info(address: str) -> dict:
    """Read an SPL Token mint account. Returns authority state.

    Keys: exists, mint_authority (base58 or None), freeze_authority
    (base58 or None), supply (raw units), decimals, address.
    Raises SolanaRpcError if no RPC endpoint answers.
    """
    last_error: Exception | None = None
    for rpc_url in RPC_ENDPOINTS:
        try:
            value = _get_account_info(rpc_url, address, timeout=10)
        except Exception as exc:  # network error / timeout / RPC error
            last_error = exc
            continue
        if value is None:
            return {"exists": False, "address": address}
        raw = base64.b64decode(value["data"][0])
        if len(raw) < 82:
            return {
                "exists": False,
                "address": address,
                "note": f"Account is {len(raw)} bytes, not a Mint account",
            }
        mint_opt, = struct.unpack_from("<I", raw, 0)
        mint_authority = b58encode(raw[4:36]) if mint_opt else None
        supply, = struct.unpack_from("<Q", raw, 36)
        decimals = raw[44]
        freeze_opt, = struct.unpack_from("<I", raw, 46)
        freeze_authority = b58encode(raw[50:82]) if freeze_opt else None
        return {
            "exists": True,
            "address": address,
            "mint_authority": mint_authority,
            "freeze_authority": freeze_authority,
            "supply_raw": supply,
            "decimals": decimals,
            "rpc": rpc_url,
        }
    raise SolanaRpcError(
        "All Solana RPC endpoints failed. Last error: "
        f"{last_error}. Check network access and try again."
    )
