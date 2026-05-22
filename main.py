"""LAN Brawl - 2D LAN Fighting Game. Entry point."""
import pygame
import sys
import time
import threading
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    STATE_MENU, STATE_LOBBY, STATE_CHAR_SELECT, STATE_FIGHTING, STATE_RESULT,
    InputBits, GAME_PORT
)
from characters.character_sword import CharacterSword
from characters.character_shield import CharacterShield
from characters.character_spin import CharacterSpin
from stages.stage import Stage
from physics.engine import PhysicsEngine
from combat.combat_system import CombatSystem
from effects.particles import ParticleSystem
from effects.screen_effects import ScreenEffects
from network.discovery import DiscoveryBroadcaster, DiscoveryScanner, get_local_ip
from network.server import GameServer
from network.client import GameClient
from network.protocol import MessageType, send_message, recv_message
from ui.menu import MenuScreen
from ui.lobby import LobbyScreen
from ui.character_select import CharacterSelectScreen
from ui.hud import HUD
from ui.result_screen import ResultScreen


CHAR_MAP = {
    "sword": CharacterSword,
    "shield": CharacterShield,
    "spin": CharacterSpin,
}


def read_input():
    """Read keyboard input and return bitmask."""
    keys = pygame.key.get_pressed()
    inp = 0
    if keys[pygame.K_a]:
        inp |= InputBits.LEFT
    if keys[pygame.K_d]:
        inp |= InputBits.RIGHT
    if keys[pygame.K_w]:
        inp |= InputBits.UP
    if keys[pygame.K_s]:
        inp |= InputBits.DOWN
    if keys[pygame.K_j]:
        inp |= InputBits.ATTACK
    if keys[pygame.K_k]:
        inp |= InputBits.JUMP
    return inp


def read_input_once(prev_input):
    """Read input, only flag buttons that were just pressed this frame."""
    curr = read_input()
    # Rising edge detection for attack and jump
    attack_rising = (curr & InputBits.ATTACK) and not (prev_input & InputBits.ATTACK)
    jump_rising = (curr & InputBits.JUMP) and not (prev_input & InputBits.JUMP)

    result = curr & (InputBits.LEFT | InputBits.RIGHT | InputBits.UP | InputBits.DOWN)
    if attack_rising:
        result |= InputBits.ATTACK
    if jump_rising:
        result |= InputBits.JUMP
    return result


class Game:
    """Main game class with state machine."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = STATE_MENU

        # State handlers
        self.menu = MenuScreen()
        self.lobby = None
        self.char_select = None
        self.hud = HUD()
        self.result_screen = None

        # Networking
        self.is_host = False
        self.server = None
        self.client = None
        self.discovery_broadcaster = None
        self.discovery_scanner = None

        # Game objects
        self.stage = Stage()
        self.physics = PhysicsEngine()
        self.combat = CombatSystem()
        self.particles = ParticleSystem()
        self.effects = ScreenEffects()
        self.players = [None, None]
        self.local_player_id = 0

        # Character selections
        self.my_char_type = "sword"
        self.opponent_char_type = "sword"

        # Input tracking for edge detection
        self.prev_input = 0

        # Client rendering state
        self.client_render_players = [None, None]

    def run(self):
        """Main game loop."""
        while self.running:
            dt = self.clock.tick(FPS)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self._handle_event(event)

            if not self.running:
                break

            # Update
            self._update(dt)

            # Draw
            self._draw()

            pygame.display.flip()

        self._cleanup()

    def _handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._handle_back()
                return

        if self.state == STATE_MENU:
            self._handle_menu_event(event)
        elif self.state == STATE_LOBBY:
            self._handle_lobby_event(event)
        elif self.state == STATE_CHAR_SELECT:
            self._handle_char_select_event(event)
        elif self.state == STATE_FIGHTING:
            pass  # Input handled in update
        elif self.state == STATE_RESULT:
            self._handle_result_event(event)

    def _handle_back(self):
        if self.state == STATE_MENU:
            self.running = False
        elif self.state == STATE_LOBBY:
            self._cleanup_network()
            self.state = STATE_MENU
        elif self.state == STATE_CHAR_SELECT:
            self._cleanup_network()
            self.state = STATE_MENU
        elif self.state == STATE_RESULT:
            self._cleanup_network()
            self.state = STATE_MENU

    def _handle_menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_UP):
                self.menu.selected = (self.menu.selected - 1) % len(self.menu.options)
            elif event.key in (pygame.K_s, pygame.K_DOWN):
                self.menu.selected = (self.menu.selected + 1) % len(self.menu.options)
            elif event.key in (pygame.K_j, pygame.K_RETURN, pygame.K_SPACE):
                self._menu_select()

    def _menu_select(self):
        idx = self.menu.selected
        if idx == 0:  # Host Game
            self.is_host = True
            self._start_host()
        elif idx == 1:  # Join Game
            self.is_host = False
            self._start_join()
        elif idx == 2:  # Quit
            self.running = False

    def _start_host(self):
        self.discovery_broadcaster = DiscoveryBroadcaster()
        self.discovery_broadcaster.start()

        self.server = GameServer()
        self.server.start_listening()

        self.lobby = LobbyScreen(True, self.discovery_broadcaster)
        self.lobby.set_status("Waiting for opponent...")
        self.state = STATE_LOBBY

    def _start_join(self):
        self.discovery_scanner = DiscoveryScanner()
        self.discovery_scanner.start()

        self.lobby = LobbyScreen(False)
        self.lobby.set_status("Searching for players...")
        self.state = STATE_LOBBY

    def _handle_lobby_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.is_host:
                # Host just waits
                pass
            else:
                # Client: navigate hosts
                hosts = self.discovery_scanner.get_hosts() if self.discovery_scanner else []
                if event.key in (pygame.K_w, pygame.K_UP) and hosts:
                    self.lobby.selected = (self.lobby.selected - 1) % len(hosts)
                elif event.key in (pygame.K_s, pygame.K_DOWN) and hosts:
                    self.lobby.selected = (self.lobby.selected + 1) % len(hosts)
                elif event.key in (pygame.K_j, pygame.K_RETURN, pygame.K_SPACE) and hosts:
                    self._challenge_host(hosts[self.lobby.selected])

    def _challenge_host(self, host):
        """Client challenges a host."""
        self.lobby.set_status(f"Connecting to {host['host_name']}...")
        self.client = GameClient()
        if self.client.connect(host["ip"]):
            self.lobby.set_status("Connected! Waiting for game start...")
            # Go to character select
            self.char_select = CharacterSelectScreen()
            self.state = STATE_CHAR_SELECT
        else:
            self.lobby.set_status("Connection failed. Try again.")

    def _handle_char_select_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.char_select.confirmed:
                return
            if event.key in (pygame.K_a, pygame.K_LEFT):
                self.char_select.selected = (self.char_select.selected - 1) % 3
            elif event.key in (pygame.K_d, pygame.K_RIGHT):
                self.char_select.selected = (self.char_select.selected + 1) % 3
            elif event.key in (pygame.K_j, pygame.K_RETURN, pygame.K_SPACE):
                self._confirm_char_select()

    def _confirm_char_select(self):
        self.my_char_type = self.char_select.get_selected_type()
        self.char_select.confirmed = True

        if self.is_host:
            # Host: send own choice, then wait for client
            self._host_char_select()
        else:
            # Client: send choice to host, wait for game start
            self._client_char_select()

    def _host_char_select(self):
        """Host handles character select: wait for client, then start game."""
        # Send host's character choice
        send_message(self.server.client_socket, MessageType.CHAR_SELECT, {"char_type": self.my_char_type})

        # Wait for client's choice in a thread to avoid blocking
        def wait_for_client():
            result = recv_message(self.server.client_socket)
            if result:
                msg_type, data = result
                if msg_type == MessageType.CHAR_SELECT:
                    self.opponent_char_type = data.get("char_type", "sword")
            # Send game start
            send_message(self.server.client_socket, MessageType.GAME_START, {
                "host_char": self.my_char_type,
                "client_char": self.opponent_char_type
            })
            # Initialize game
            pygame.event.post(pygame.event.Event(pygame.USEREVENT + 1))

        threading.Thread(target=wait_for_client, daemon=True).start()

    def _client_char_select(self):
        """Client handles character select: send choice, wait for game start."""
        send_message(self.client.server_socket, MessageType.CHAR_SELECT, {"char_type": self.my_char_type})

        def wait_for_start():
            while True:
                result = recv_message(self.client.server_socket)
                if result:
                    msg_type, data = result
                    if msg_type == MessageType.GAME_START:
                        self.opponent_char_type = data.get("host_char", "sword")
                        pygame.event.post(pygame.event.Event(pygame.USEREVENT + 1))
                        break

        threading.Thread(target=wait_for_start, daemon=True).start()

    def _handle_result_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_UP):
                self.result_screen.selected = (self.result_screen.selected - 1) % 2
            elif event.key in (pygame.K_s, pygame.K_DOWN):
                self.result_screen.selected = (self.result_screen.selected + 1) % 2
            elif event.key in (pygame.K_j, pygame.K_RETURN, pygame.K_SPACE):
                if self.result_screen.selected == 0:
                    # Play again -> character select
                    self.char_select = CharacterSelectScreen()
                    self.char_select.confirmed = False
                    self.state = STATE_CHAR_SELECT
                else:
                    # Quit
                    self._cleanup_network()
                    self.state = STATE_MENU

    def _update(self, dt):
        if self.state == STATE_MENU:
            self.menu.update(dt)

        elif self.state == STATE_LOBBY:
            self.lobby.update(dt)
            if self.is_host:
                self._update_host_lobby()
            else:
                self._update_client_lobby()

        elif self.state == STATE_CHAR_SELECT:
            self.char_select.update(dt)
            self._update_char_select()

        elif self.state == STATE_FIGHTING:
            self._update_fighting()

        elif self.state == STATE_RESULT:
            self.result_screen.update(dt)

    def _update_host_lobby(self):
        if self.server and not self.server.connected:
            if self.server.accept_client():
                self.lobby.set_status("Player connected!")
                # Go to character select
                self.char_select = CharacterSelectScreen()
                self.state = STATE_CHAR_SELECT

    def _update_client_lobby(self):
        if self.discovery_scanner:
            hosts = self.discovery_scanner.get_hosts()
            self.lobby.set_hosts(hosts)

    def _update_char_select(self):
        # Check for game start event (posted by network threads)
        pass  # Events handled in _handle_event via USEREVENT+1

    def _update_fighting(self):
        if self.is_host:
            self._update_host_fighting()
        else:
            self._update_client_fighting()

    def _update_host_fighting(self):
        """Host: run authoritative game loop."""
        # Read host input
        host_input = read_input()

        if self.server:
            self.server.set_host_input(host_input)
            events = self.server.game_step()
        else:
            # Local mode (no server): run game logic directly
            events = self._local_game_step(host_input)

        # Process events locally
        for evt in events:
            if evt["type"] == "hit":
                if evt.get("was_parried"):
                    self.particles.emit_parry(evt["x"], evt["y"])
                    self.effects.trigger_shake(6)
                else:
                    self.particles.emit_hit(evt["x"], evt["y"])
                    self.effects.trigger_shake(min(15, 3 + evt.get("damage", 0) * 0.3))
                    self.effects.trigger_hitstop(min(5, 2 + int(evt.get("damage", 0) / 10)))
            elif evt["type"] == "death":
                self.particles.emit_death(640, 400)

        # Update local effects
        self.effects.update()
        self.particles.update()

        # Send state to client
        if self.server:
            self.server.send_state()

        # Check game over
        if self.server:
            winner = self.server.check_game_over()
        else:
            winner = self._check_local_game_over()
        if winner is not None:
            self._end_game(winner)

    def _local_game_step(self, host_input):
        """Run one game step locally (no server)."""
        if self.effects.is_frozen():
            self.effects.update()
            self.particles.update()
            return []

        events = []
        inputs = [host_input, 0]  # Second player has no input in local test

        for i, player in enumerate(self.players):
            if player is None:
                continue
            opponent = self.players[1 - i] if self.players[1 - i] else None
            player.update(inputs[i], opponent, self.physics, self.stage.get_platforms())

        # Combat
        attacker_inputs = {0: inputs[0], 1: inputs[1]}
        hits = self.combat.check_attacks(self.players, attacker_inputs)
        for hit in hits:
            events.append({
                "type": "hit",
                "attacker": hit.attacker_id,
                "defender": hit.defender_id,
                "x": hit.hit_position[0],
                "y": hit.hit_position[1],
                "damage": hit.damage,
                "was_parried": hit.was_parried
            })

        # Check deaths
        for player in self.players:
            if player and player.alive and player.check_death():
                events.append({"type": "death", "player": player.player_id})
                if player.stocks > 0:
                    spawn = self.stage.get_spawn(player.player_id)
                    player.respawn()
                    player.x, player.y = spawn

        self.effects.update()
        self.particles.update()
        return events

    def _check_local_game_over(self):
        """Check game over in local mode."""
        for player in self.players:
            if player and player.stocks <= 0:
                return 1 - player.player_id
        return None

    def _update_client_fighting(self):
        """Client: send input, render from server state."""
        # Read and send input
        inp = read_input()
        self.client.send_input(inp)

        # Get state from server
        state = self.client.get_state()
        if state:
            self._apply_state(state)

        # Process events
        events = self.client.get_events()
        for evt in events:
            data = evt.get("data", {})
            if evt["type"] == MessageType.HIT_EVENT:
                if data.get("was_parried"):
                    self.particles.emit_parry(data.get("x", 640), data.get("y", 400))
                else:
                    self.particles.emit_hit(data.get("x", 640), data.get("y", 400))
            elif evt["type"] == MessageType.DEATH_EVENT:
                self.particles.emit_death(640, 400)

        # Also process events embedded in state
        if state and "events" in state:
            for evt in state["events"]:
                if evt["type"] == "hit":
                    if evt.get("was_parried"):
                        self.particles.emit_parry(evt["x"], evt["y"])
                        self.effects.trigger_shake(6)
                    else:
                        self.particles.emit_hit(evt["x"], evt["y"])
                        self.effects.trigger_shake(min(15, 3 + evt.get("damage", 0) * 0.3))
                        self.effects.trigger_hitstop(min(5, 2 + int(evt.get("damage", 0) / 10)))
                elif evt["type"] == "death":
                    self.particles.emit_death(640, 400)

        # Check game over from state
        if state:
            for p in state.get("players", []):
                if p["stocks"] <= 0:
                    winner_id = 1 - p["id"]
                    is_local = (winner_id == self.local_player_id)
                    self.result_screen = ResultScreen(winner_id, is_local)
                    self.state = STATE_RESULT
                    break

        self.effects.update()
        self.particles.update()

    def _apply_state(self, state):
        """Apply server state to local render objects."""
        for p_data in state.get("players", []):
            pid = p_data["id"]
            char_type = p_data["char_type"]
            klass = CHAR_MAP.get(char_type, CharacterSword)
            char = klass.deserialize(p_data)
            self.client_render_players[pid] = char

    def _start_fighting(self):
        """Initialize the fighting scene."""
        # Create characters
        p1_class = CHAR_MAP[self.my_char_type]
        p2_class = CHAR_MAP[self.opponent_char_type]

        if self.is_host:
            self.local_player_id = 0
            spawn1 = self.stage.get_spawn(0)
            spawn2 = self.stage.get_spawn(1)
            self.players[0] = p1_class(0, spawn1[0], spawn1[1])
            self.players[1] = p2_class(1, spawn2[0], spawn2[1])
            if self.server:
                self.server.players = self.players
        else:
            self.local_player_id = 1
            # Client: players will be rendered from server state
            spawn1 = self.stage.get_spawn(0)
            spawn2 = self.stage.get_spawn(1)
            self.client_render_players[0] = p2_class(0, spawn1[0], spawn1[1])
            self.client_render_players[1] = p1_class(1, spawn2[0], spawn2[1])

        self.particles = ParticleSystem()
        self.effects = ScreenEffects()
        self.state = STATE_FIGHTING

    def _end_game(self, winner_id):
        is_local = (winner_id == self.local_player_id)
        if self.is_host:
            self.server.send_event(MessageType.GAME_OVER, {"winner": winner_id})
        self.result_screen = ResultScreen(winner_id, is_local)
        self.state = STATE_RESULT

    def _draw(self):
        if self.state == STATE_MENU:
            self.menu.draw(self.screen)

        elif self.state == STATE_LOBBY:
            self.lobby.draw(self.screen)

        elif self.state == STATE_CHAR_SELECT:
            self.char_select.draw(self.screen)

        elif self.state == STATE_FIGHTING:
            self._draw_fighting()

        elif self.state == STATE_RESULT:
            self.result_screen.draw(self.screen)

    def _draw_fighting(self):
        """Draw the fighting scene."""
        offset = self.effects.get_offset()

        # Stage
        self.stage.draw(self.screen)

        # Characters
        if self.is_host:
            for player in self.players:
                if player and player.alive:
                    player.draw(self.screen, offset)
        else:
            for player in self.client_render_players:
                if player and player.alive:
                    player.draw(self.screen, offset)

        # Particles
        self.particles.draw(self.screen, offset)

        # HUD
        if self.is_host:
            if self.players[0] and self.players[1]:
                self.hud.draw(self.screen, self.players[0], self.players[1])
        else:
            if self.client_render_players[0] and self.client_render_players[1]:
                self.hud.draw(self.screen, self.client_render_players[0], self.client_render_players[1])

        # Screen effects
        self.effects.draw(self.screen)

        # Controls overlay
        font = pygame.font.SysFont("Arial", 16)
        ctrl_text = font.render("A/D: Move  W/S: Direction  J: Attack  K: Jump", True, (80, 80, 80))
        self.screen.blit(ctrl_text, (SCREEN_WIDTH // 2 - ctrl_text.get_width() // 2, SCREEN_HEIGHT - 20))

    def _cleanup_network(self):
        if self.discovery_broadcaster:
            self.discovery_broadcaster.stop()
            self.discovery_broadcaster = None
        if self.discovery_scanner:
            self.discovery_scanner.stop()
            self.discovery_scanner = None
        if self.server:
            self.server.stop()
            self.server = None
        if self.client:
            self.client.disconnect()
            self.client = None

    def _cleanup(self):
        self._cleanup_network()
        pygame.quit()


def main():
    game = Game()

    # Custom event handler for game start from network threads
    GAME_START_EVENT = pygame.USEREVENT + 1

    # We need to patch the event handling to catch USEREVENT
    original_handle = game._handle_event

    def patched_handle(event):
        if event.type == GAME_START_EVENT:
            game._start_fighting()
            return
        original_handle(event)

    game._handle_event = patched_handle

    game.run()


if __name__ == "__main__":
    main()
