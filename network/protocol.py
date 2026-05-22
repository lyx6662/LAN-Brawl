"""Network message protocol: JSON encoding with 4-byte length prefix."""
import json
import struct


class MessageType:
    # Discovery
    DISCOVER_REQUEST = "discover_req"
    DISCOVER_RESPONSE = "discover_resp"

    # Lobby
    CHALLENGE = "challenge"
    CHALLENGE_ACCEPT = "challenge_accept"
    CHALLENGE_DECLINE = "challenge_decline"

    # Game setup
    CHAR_SELECT = "char_select"
    GAME_START = "game_start"

    # Game runtime
    INPUT = "input"
    STATE = "state"
    HIT_EVENT = "hit_event"
    DEATH_EVENT = "death_event"
    GAME_OVER = "game_over"


def encode_message(msg_type, payload=None):
    """Encode a message as JSON with 4-byte big-endian length prefix."""
    msg = {"type": msg_type, "data": payload or {}}
    json_bytes = json.dumps(msg).encode("utf-8")
    length_prefix = struct.pack("!I", len(json_bytes))
    return length_prefix + json_bytes


def decode_message(data):
    """Decode a message from bytes. Returns (type, payload) or raises."""
    msg = json.loads(data.decode("utf-8"))
    return msg["type"], msg.get("data", {})


def send_message(sock, msg_type, payload=None):
    """Send a framed message on a TCP socket."""
    data = encode_message(msg_type, payload)
    sock.sendall(data)


def recv_message(sock):
    """Receive a framed message from a TCP socket. Returns (type, payload) or None on disconnect."""
    # Read 4-byte length prefix
    length_bytes = _recv_exact(sock, 4)
    if length_bytes is None:
        return None

    length = struct.unpack("!I", length_bytes)[0]
    if length > 65536:  # sanity check
        return None

    # Read payload
    payload_bytes = _recv_exact(sock, length)
    if payload_bytes is None:
        return None

    return decode_message(payload_bytes)


def _recv_exact(sock, num_bytes):
    """Read exactly num_bytes from socket. Returns None on disconnect."""
    data = b""
    while len(data) < num_bytes:
        try:
            chunk = sock.recv(num_bytes - len(data))
            if not chunk:
                return None
            data += chunk
        except (ConnectionError, OSError):
            return None
    return data
