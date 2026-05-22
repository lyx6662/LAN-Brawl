"""LAN discovery: UDP broadcast (host) and scan (client)."""
import socket
import threading
import time
import json
from config import DISCOVERY_PORT, DISCOVERY_BROADCAST_INTERVAL, DISCOVERY_TIMEOUT, BROADCAST_ADDR
from network.protocol import MessageType


def get_local_ip():
    """Get the local IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class DiscoveryBroadcaster:
    """Broadcasts game availability on LAN. Runs in a daemon thread."""

    def __init__(self):
        self.running = False
        self.thread = None
        self.host_name = socket.gethostname()
        self.local_ip = get_local_ip()

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._broadcast_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _broadcast_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(1.0)

        msg = json.dumps({
            "type": MessageType.DISCOVER_RESPONSE,
            "host_name": self.host_name,
            "ip": self.local_ip
        }).encode("utf-8")

        while self.running:
            try:
                sock.sendto(msg, (BROADCAST_ADDR, DISCOVERY_PORT))
            except Exception:
                pass
            time.sleep(DISCOVERY_BROADCAST_INTERVAL)

        sock.close()


class DiscoveryScanner:
    """Scans for game hosts on LAN. Runs in a daemon thread."""

    def __init__(self):
        self.running = False
        self.thread = None
        self.found_hosts = []
        self.lock = threading.Lock()

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._scan_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def get_hosts(self):
        """Get list of found hosts, removing stale ones."""
        with self.lock:
            now = time.time()
            self.found_hosts = [
                h for h in self.found_hosts
                if now - h["last_seen"] < DISCOVERY_TIMEOUT
            ]
            return list(self.found_hosts)

    def _scan_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("", DISCOVERY_PORT))
        except OSError:
            # Port might be in use, try anyway
            pass
        sock.settimeout(1.0)

        while self.running:
            try:
                data, addr = sock.recvfrom(1024)
                msg = json.loads(data.decode("utf-8"))
                if msg.get("type") == MessageType.DISCOVER_RESPONSE:
                    ip = msg.get("ip", addr[0])
                    host_name = msg.get("host_name", "Unknown")
                    self._update_host(ip, host_name)
            except socket.timeout:
                pass
            except Exception:
                pass

        sock.close()

    def _update_host(self, ip, host_name):
        with self.lock:
            for h in self.found_hosts:
                if h["ip"] == ip:
                    h["last_seen"] = time.time()
                    h["host_name"] = host_name
                    return
            self.found_hosts.append({
                "ip": ip,
                "host_name": host_name,
                "last_seen": time.time()
            })
