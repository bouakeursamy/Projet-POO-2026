import math
import random
from model.finish_line import FinishLine
from pathlib import Path
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, CAR_WIDTH, CAR_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    CAR_COLORS, COLOR_BLOCK_TEXT, COLOR_CAR_WINDOW, COLOR_CAR_STRIPE,
    COLOR_GOLD, COLOR_CHECKER, CONFETTI_COLORS, CONFETTI_COUNT,
    CONFETTI_SPEED, GameState
)
from model.car import Car
from model.road_tile import RoadTile
from model.game_model import GameModel


class GameView:
    """Dessine les différents écrans du jeu avec Pygame."""

    def __init__(self, screen: pygame.Surface):
        """Prépare la fenêtre, les images, les polices et les décorations.

        Parameters
        ----------
        screen : pygame.Surface
            Surface principale dans laquelle le jeu est dessiné.
        """
        self.screen = screen
        # Charger l'image de fond du menu
        image_path = (
            Path(__file__).resolve().parents[1]
            / "assets"
            / "menu_background.png"
        )

        self.menu_background = pygame.image.load(
            str(image_path)
        ).convert()

        # Charger les aperçus des trois circuits
        assets_dir = Path(__file__).resolve().parents[1] / "assets"

        self.circuit_previews = []

        for numero in range(1, 4):
            image_path = assets_dir / f"circuit{numero}_preview.png"
            image = pygame.image.load(str(image_path)).convert()
            image = pygame.transform.smoothscale(image, (480, 360))
            self.circuit_previews.append(image)

        # Adapter l'image aux dimensions de la fenêtre
        self.menu_background = pygame.transform.smoothscale(
            self.menu_background,
            self.screen.get_size()
        )

        self.font = pygame.font.SysFont("Arial", 24)
        self.big_font = pygame.font.SysFont("Arial", 110, bold=True)
        self.checker = self._build_checker()
        self.confetti = []
        for i in range(CONFETTI_COUNT):
            x = random.randint(0, WINDOW_WIDTH)
            y = random.randint(0, WINDOW_HEIGHT)
            self.confetti.append((x, y))

    def draw(self, model: GameModel) -> None:
        """Affiche l'écran correspondant à l'état actuel du jeu.

        Parameters
        ----------
        model : GameModel
            Modèle contenant l'état et les données de la partie.
        """
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.SELECTION:
            self._draw_selection(model)
        elif model.state == GameState.CAR_SELECTION:
            self._draw_car_selection(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.FINISHED:
            self._draw_finished(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu principal : le titre et les deux choix.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        self.screen.blit(self.menu_background, (0, 0))
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Entrée)", GameState.SELECTION),
                   ("QUITTER (Échap)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les voitures et les informations de course.

        Parameters
        ----------
        model : GameModel
            Modèle contenant le circuit et les voitures des joueurs.
        """
        for row in model.circuit.grid:
            for tile in row:
                self._draw_tile(tile)

        if model.circuit is None:
            return
        for index, car in enumerate(model.cars):
            self._draw_car(car, CAR_COLORS[index])
        self._draw_race_info(model)
        bottom = (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30)
        self._draw_timer(model, "Temps", bottom)
        self._draw_countdown(model)

    def _draw_car(self, car: Car, color: tuple[int, int, int]) -> None:
        """Dessine une voiture tournée selon son angle.

        Parameters
        ----------
        car : Car
            Voiture à dessiner.
        color : tuple[int, int, int]
            Couleur de la voiture.
        """
        surf = self._build_car_image(car.name, color)
        rotated = pygame.transform.rotate(surf, math.degrees(car.angle))
        rect = rotated.get_rect(center=(int(car.x), int(car.y)))
        self.screen.blit(rotated, rect)

    def _build_car_image(self, name: str,
                         color: tuple[int, int, int]) -> pygame.Surface:
        """Dessine une voiture qui pointe vers la droite, selon son modèle.

        Parameters
        ----------
        name : str
            Nom du modèle : « Équilibrée », « Rapide » ou « Agile ».
        color : tuple[int, int, int]
            Couleur du joueur.

        Returns
        -------
        pygame.Surface
            Image de la voiture, sur un fond transparent.
        """
        surf = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(surf, color, (0, 0, CAR_HEIGHT, CAR_WIDTH),
                         border_radius=5)
        if name == "Rapide":
            # une bande de course sur toute la longueur et un aileron
            stripe_y = CAR_WIDTH // 2 - 2
            pygame.draw.rect(surf, COLOR_CAR_STRIPE,
                             (0, stripe_y, CAR_HEIGHT, 4))
            pygame.draw.rect(surf, COLOR_CAR_WINDOW, (0, 0, 4, CAR_WIDTH))
        elif name == "Agile":
            # un rond blanc sur le toit
            center = (CAR_HEIGHT // 3, CAR_WIDTH // 2)
            pygame.draw.circle(surf, COLOR_CAR_STRIPE, center,
                               CAR_WIDTH // 4)
        # le pare-brise, vers l'avant de la voiture (à droite)
        window = (CAR_HEIGHT * 3 // 5, 3, CAR_HEIGHT // 6, CAR_WIDTH - 6)
        pygame.draw.rect(surf, COLOR_CAR_WINDOW, window, border_radius=2)
        return surf

    def _draw_car_selection(self, model: GameModel) -> None:
        """Dessine le choix de la voiture de chaque joueur.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        self.screen.blit(self.menu_background, (0, 0))
        descriptions = ["Bonne partout",
                        "Très rapide, mais tourne large",
                        "Tourne serré, mais moins rapide"]
        keys = ["Q / D", "Flèches gauche / droite"]
        cx = WINDOW_WIDTH // 2
        title = self.font.render("Choisis ta voiture", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 100)))

        for i in range(2):
            x = WINDOW_WIDTH // 4 + i * WINDOW_WIDTH // 2
            choice = model.car_choices[i]
            name = model.car_model_names[choice]
            header = self.font.render(f"Joueur {i + 1} ({keys[i]})", True,
                                      CAR_COLORS[i])
            self.screen.blit(header, header.get_rect(center=(x, 200)))

            image = self._build_car_image(name, CAR_COLORS[i])
            image = pygame.transform.scale(image,
                                           (CAR_HEIGHT * 3, CAR_WIDTH * 3))
            self.screen.blit(image, image.get_rect(center=(x, 320)))

            label = self.font.render(f"< {name} >", True, COLOR_TEXT)
            self.screen.blit(label, label.get_rect(center=(x, 430)))
            text = self.font.render(descriptions[choice], True, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=(x, 470)))

        hint = self.font.render("Entrée : lancer la course   Échap : retour",
                                True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, 620)))

    def _draw_tile(self, tile: RoadTile) -> None:
        """Dessine une case et écrit la lettre de son bloc.

        Parameters
        ----------
        tile : RoadTile
            Case à dessiner.
        """
        rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                           TILE_SIZE, TILE_SIZE)
        self.screen.blit(tile.get_sprite(TILE_SIZE), rect)

        # Afficher un damier à la place de la lettre L
        if isinstance(tile.block, FinishLine):
            taille = TILE_SIZE // 4

            for ligne in range(4):
                for colonne in range(4):
                    couleur = (255, 255, 255) if (ligne + colonne) % 2 == 0 else (0, 0, 0)

                    x = rect.x + colonne * taille
                    y = rect.y + ligne * taille

                    pygame.draw.rect(self.screen, couleur, (x, y, taille, taille))

            return

        if tile.block is None or tile.block.letter == "B":
            return
        label = tile.block.letter
        if label == "C":
            label = label + str(tile.block.number)
        text = self.font.render(label, True, COLOR_BLOCK_TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
 
    def _draw_selection(self, model: GameModel) -> None:
        """
        Affiche les circuits et l'aperçu du circuit sélectionné.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        self.screen.blit(self.menu_background, (0, 0))

        cx = WINDOW_WIDTH // 2

        # Titre du menu
        title = self.font.render(
            "Choisis un circuit", True, COLOR_ACCENT
        )
        self.screen.blit(
            title, title.get_rect(center=(cx, 120))
        )

        # Liste des circuits à gauche
        for i, name in enumerate(model.circuit_names):
            selected = i == model.selected_index
            color = COLOR_ACCENT if selected else COLOR_TEXT
            border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER

            rect = pygame.Rect(60, 220 + i * 80, 280, 50)

            pygame.draw.rect(
                self.screen, COLOR_PANEL, rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, border, rect, 2, border_radius=8
            )

            text = self.font.render(name, True, color)
            self.screen.blit(
                text, text.get_rect(center=rect.center)
            )

        # Afficher l'aperçu du circuit sélectionné à droite
        preview = self.circuit_previews[model.selected_index]

        preview_rect = preview.get_rect(
            center=(WINDOW_WIDTH * 3 // 4, WINDOW_HEIGHT // 2 + 15)
        )

        pygame.draw.rect(
            self.screen,
            COLOR_ACCENT,
            preview_rect.inflate(12, 12),
            3,
            border_radius=8
        )

        self.screen.blit(preview, preview_rect)

    def _draw_race_info(self, model: GameModel) -> None:
        """Affiche les tours et les checkpoints des deux joueurs.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        race = model.race
        for i in range(2):
            lap = min(race.laps[i] + 1, race.total_laps)
            info = (f"J{i + 1}   Tour {lap}/{race.total_laps}"
                    f"   Checkpoints {race.checkpoints[i]}"
                    f"/{race.total_checkpoints}")
            text = self.font.render(info, True, CAR_COLORS[i])
            x = 20 + i * WINDOW_WIDTH // 2
            rect = text.get_rect(topleft=(x, 16))
            pygame.draw.rect(self.screen, COLOR_PANEL, rect.inflate(16, 8),
                             border_radius=6)
            self.screen.blit(text, rect)

    def _draw_finished(self, model: GameModel) -> None:
        """Dessine l'écran de fin : le gagnant et le retour au menu.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        cx = WINDOW_WIDTH // 2
        winner = model.race.winner
        self._draw_finish_background()
        car = model.cars[winner - 1]
        image = self._build_car_image(car.name, CAR_COLORS[winner - 1])
        image = pygame.transform.scale(image, (CAR_HEIGHT * 4, CAR_WIDTH * 4))
        self.screen.blit(image, image.get_rect(center=(cx, 160)))
        title = self.font.render(f"Le joueur {winner} a gagné !", True,
                                 CAR_COLORS[winner - 1])
        self.screen.blit(title, title.get_rect(center=(cx, 300)))
        self._draw_timer(model, "Temps de la course", (cx, 350))
        hint = self.font.render("Entrée ou Échap : retour au menu", True,
                                COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, 400)))

    def _build_checker(self) -> pygame.Surface:
        """Dessine un damier noir et blanc de la taille de la fenêtre.

        Returns
        -------
        pygame.Surface
            Image du damier.
        """
        surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        for row in range(WINDOW_HEIGHT // TILE_SIZE + 1):
            for col in range(WINDOW_WIDTH // TILE_SIZE + 1):
                color = COLOR_CHECKER[(row + col) % 2]
                rect = (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(surf, color, rect)
        return surf

    def _draw_finish_background(self) -> None:
        """Dessine le damier, les confettis qui tombent et le cadre doré."""
        self.screen.blit(self.checker, (0, 0))
        fall = pygame.time.get_ticks() / 1000 * CONFETTI_SPEED
        for i, (x, y) in enumerate(self.confetti):
            color = CONFETTI_COLORS[i % len(CONFETTI_COLORS)]
            new_y = (y + fall) % WINDOW_HEIGHT
            pygame.draw.rect(self.screen, color, (x, new_y, 8, 14))
        frame = pygame.Rect(0, 0, 520, 400)
        frame.center = (WINDOW_WIDTH // 2, 240)
        pygame.draw.rect(self.screen, COLOR_PANEL, frame, border_radius=16)
        pygame.draw.rect(self.screen, COLOR_GOLD, frame, 4, border_radius=16)

    def _draw_timer(self, model: GameModel, label: str,
                    center: tuple[int, int]) -> None:
        """Affiche le chronomètre de la course.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        label : str
            Texte écrit avant le temps.
        center : tuple[int, int]
            Centre du texte à l'écran, en pixels.
        """
        hundredths = int(model.race.elapsed_time * 100)
        minutes = hundredths // 6000
        secs = hundredths // 100 % 60
        cents = hundredths % 100
        chrono = f"{minutes:02d}:{secs:02d}.{cents:02d}"
        text = self.font.render(f"{label} : {chrono}", True, COLOR_TEXT)
        rect = text.get_rect(center=center)
        pygame.draw.rect(self.screen, COLOR_PANEL, rect.inflate(16, 8),
                         border_radius=6)
        self.screen.blit(text, rect)

    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche 3, 2, 1 puis GO au centre de l'écran avant le départ.

        Parameters
        ----------
        model : GameModel
            Modèle du jeu.
        """
        if model.countdown > 0:
            label = str(math.ceil(model.countdown))
        elif model.go_time > 0:
            label = "GO"
        else:
            return
        center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        pygame.draw.circle(self.screen, COLOR_PANEL, center, 100)
        pygame.draw.circle(self.screen, COLOR_ACCENT, center, 100, 6)
        text = self.big_font.render(label, True, COLOR_ACCENT)
        self.screen.blit(text, text.get_rect(center=center))
