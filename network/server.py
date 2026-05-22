"""Authoritative game server (host)."""
import socket
import threading
import time
from config import GAME_PORT, FPS, InputBits
from network.protocol import MessageType, send_message, recv_message
from network.discovery import get_local_ip
from physics.engine import PhysicsEngine
from combat.combat_system import CombatSystem
from stages.stage import Stage
from effects.particles import ParticleSystem
from effects.screen_effects import ScreenEffects
from characters.base_character import DEAD


class GameServer:
    """Authoritative host: runs game simulation and broadcasts state."""

    def __init__(self):
        self.local_ip = get_local_ip()
        self.listen_socket = None
        self.client_socket = None
        self.running = False
        self.connected = False

        # Game state
        self.physics = PhysicsEngine()
        self.combat = CombatSystem()
        self.stage = Stage()
        self.particles = ParticleSystem()
        self.effects = ScreenEffects()
        self.players = [None, None]
        self.tick = 0

        # Input buffers
        self.client_input = 0
        self.host_input = 0
        self.input_lock = threading.Lock()

        # Network
        self.client_thread = None
        self.events_buffer = []

    def start_listening(self):
        """Start listening for client connections."""
        self.listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.listen_socket.bind(("0.0.0.0", GAME_PORT))
        self.listen_socket.listen(1)
        self.listen_socket.settimeout(1.0)
        self.running = True

    def accept_client(self):
        """Try to accept a client connection. Returns True if connected."""
        try:
            self.client_socket, addr = self.listen_socket.accept()
            self.client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.connected = True

            # Start receiving client input in background
            self.client_thread = threading.Thread(target=self._receive_client_input, daemon=True)
            self.client_thread.start()

            return True
        except socket.timeout:
            return False

    def stop(self):
        self.running = False
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except Exception:
                pass
        if self.listen_socket:
            try:
                self.listen_socket.close()
            except Exception:
                pass

    def set_host_input(self, input_bits):
        """Set the host player's input (called from main thread)."""
        self.host_input = input_bits

    def send_state(self):
        """Send current game state to client."""
        if not self.connected:
            return
        try:
            state = self._build_state_payload()
            send_message(self.client_socket, MessageType.STATE, state)
        except Exception:
            self.connected = False

    def send_event(self, event_type, data):
        """Send a game event to client."""
        if not self.connected:
            return
        try:
            send_message(self.client_socket, event_type, data)
        except Exception:
            pass

    def _receive_client_input(self):
        """Background thread: receive client input."""
        while self.running and self.connected:
            result = recv_message(self.client_socket)
            if result is None:
                self.connected = False
                break
            msg_type, data = result
            if msg_type == MessageType.INPUT:
                with self.input_lock:
                    self.client_input = data.get("input", 0)

    def _build_state_payload(self):
        """Serialize full game state."""
        return {
            "tick": self.tick,
            "players": [p.serialize() for p in self.players if p],
            "events": list(self.events_buffer),
        }

    def game_step(self):
        """Run one authoritative game step. Returns list of events."""
        self.tick += 1
        self.events_buffer = []

        if self.effects.is_frozen():
            self.effects.update()
            self.particles.update()
            return []

        # Get inputs
        with self.input_lock:
            client_inp = self.client_input
        host_inp = self.host_input

        inputs = [host_inp, client_inp]

        # Update players
        for i, player in enumerate(self.players):
            if player is None:
                continue
            opponent = self.players[1 - i] if self.players[1 - i] else None
            inp = inputs[i]
            player.update(inp, opponent, self.physics, self.stage.get_platforms())

        # Combat
        attacker_inputs = {0: host_inp, 1: client_inp}
        hits = self.combat.check_attacks(self.players, attacker_inputs)
        for hit in hits:
            self.events_buffer.append({
                "type": "hit",
                "attacker": hit.attacker_id,
                "defender": hit.defender_id,
                "x": hit.hit_position[0],
                "y": hit.hit_position[1],
                "damage": hit.damage,
                "was_parried": hit.was_parried
            })
            # Effects
            if hit.was_parried:
                self.particles.emit_parry(hit.hit_position[0], hit.hit_position[1])
                self.effects.trigger_shake(6)
            else:
                self.particles.emit_hit(hit.hit_position[0], hit.hit_position[1])
                self.effects.trigger_shake(min(15, 3 + hit.damage * 0.3))
                self.effects.trigger_hitstop(min(5, 2 + int(hit.damage / 10)))
                self.effects.trigger_flash(min(150, 50 + int(hit.damage)))

        # Check deaths
        for player in self.players:
            if player and player.alive and player.check_death():
                self.events_buffer.append({
                    "type": "death",
                    "player": player.player_id
                })
                self.particles.emit_death(player.x, player.y)
                self.effects.trigger_shake(15)
                self.effects.trigger_hitstop(8)

                # Respawn after delay (simplified: immediate)
                if player.stocks > 0:
                    spawn = self.stage.get_spawn(player.player_id)
                    player.respawn()
                    player.x, player.y = spawn

        # Update effects
        self.effects.update()
        self.particles.update()

        return self.events_buffer

    def check_game_over(self):
        """Check if any player has lost all stocks. Returns winner_id or None."""
        for player in self.players:
            if player and player.stocks <= 0:
                return 1 - player.player_id
        return None
