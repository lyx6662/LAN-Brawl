"""Game client: connects to host, sends input, receives state."""
import socket
import threading
from config import GAME_PORT, InputBits
from network.protocol import MessageType, send_message, recv_message
from characters.base_character import BaseCharacter


class GameClient:
    """Client player: sends input to host, receives game state."""

    def __init__(self):
        self.server_socket = None
        self.connected = False
        self.running = False

        # Latest state from server
        self.latest_state = None
        self.state_lock = threading.Lock()

        # Events from server
        self.events = []
        self.events_lock = threading.Lock()

        # Receiver thread
        self.receiver_thread = None

    def connect(self, host_ip):
        """Connect to host server."""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            self.server_socket.connect((host_ip, GAME_PORT))
            self.connected = True
            self.running = True

            # Start receiving state in background
            self.receiver_thread = threading.Thread(target=self._receive_state, daemon=True)
            self.receiver_thread.start()

            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False

    def disconnect(self):
        self.running = False
        self.connected = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass

    def send_input(self, input_bits):
        """Send input bitmask to server."""
        if not self.connected:
            return
        try:
            send_message(self.server_socket, MessageType.INPUT, {"input": input_bits})
        except Exception:
            self.connected = False

    def get_state(self):
        """Get the latest game state from server."""
        with self.state_lock:
            return self.latest_state

    def get_events(self):
        """Get and clear pending events."""
        with self.events_lock:
            events = list(self.events)
            self.events.clear()
            return events

    def _receive_state(self):
        """Background thread: receive game state from server."""
        while self.running and self.connected:
            result = recv_message(self.server_socket)
            if result is None:
                self.connected = False
                break

            msg_type, data = result

            if msg_type == MessageType.STATE:
                with self.state_lock:
                    self.latest_state = data
            elif msg_type in (MessageType.HIT_EVENT, MessageType.DEATH_EVENT, MessageType.GAME_OVER):
                with self.events_lock:
                    self.events.append({"type": msg_type, "data": data})
