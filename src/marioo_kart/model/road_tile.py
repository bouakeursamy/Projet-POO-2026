
"""Case du circuit : sa position, son terrain et son bloc."""

import random

import pygame

from constants import TILE_SIZE
from model.terrain import Terrain, Wall, Grass, Ice, Dirt, Road
from model.boost import Boost


class RoadTile:
    """Représente une case du circuit et son terrain."""

    def __init__(self, col: int, row: int, terrain: Terrain) -> None:
        """
        Initialise la position et le terrain de la case.

        Parameters
        ----------
        col : int
            Colonne de la case.
        row : int
            Ligne de la case.
        terrain : Terrain
            Terrain associé à la case.
        """
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = None
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """
        Retourne l'image de la case, en la créant si nécessaire.

        Parameters
        ----------
        tile_size : int
            Taille de la case en pixels.

        Returns
        -------
        pygame.Surface
            Image de la case.
        """
        if self.sprite is not None:
            if self.sprite.get_width() == tile_size:
                return self.sprite

        surface = pygame.Surface((tile_size, tile_size))
        surface.fill(self.terrain.color)

        # Ajouter les motifs des terrains
        if isinstance(self.terrain, Grass):
            self._draw_grass(surface, tile_size)

        elif isinstance(self.terrain, Ice):
            self._draw_ice(surface, tile_size)

        elif isinstance(self.terrain, Dirt):
            self._draw_dirt(surface, tile_size)

        elif isinstance(self.terrain, Road):
            self._draw_road(surface, tile_size)

        # Dessiner un motif de briques pour les murs
        if isinstance(self.terrain, Wall):
            joint_color = (85, 35, 35)
            brick_height = tile_size // 4
            brick_width = tile_size // 2

            # Dessiner les joints horizontaux
            for y in range(brick_height, tile_size, brick_height):
                pygame.draw.line(
                    surface,
                    joint_color,
                    (0, y),
                    (tile_size, y),
                    2
                )

            # Dessiner les joints verticaux en quinconce
            for line in range(4):
                offset = 0

                if line % 2 == 1:
                    offset = brick_width // 2

                for x in range(offset, tile_size, brick_width):
                    if x > 0:
                        pygame.draw.line(
                            surface,
                            joint_color,
                            (x, line * brick_height),
                            (x, (line + 1) * brick_height),
                            2
                        )

        # Dessiner le bloc de boost au centre de la case
        if isinstance(self.block, Boost):
            size = tile_size // 2
            position = (tile_size - size) // 2

            pygame.draw.rect(
                surface,
                (255, 215, 0),
                (position, position, size, size),
                border_radius=5
            )

            # Afficher la lettre B sur le boost
            font = pygame.font.Font(None, tile_size // 2)
            text = font.render("B", True, (0, 0, 0))
            text_rect = text.get_rect(
                center=(tile_size // 2, tile_size // 2)
            )
            surface.blit(text, text_rect)

        self.sprite = surface
        return self.sprite

    def _draw_grass(
        self, surface: pygame.Surface, tile_size: int
    ) -> None:
        """
        Dessine des petites touffes d'herbe.

        Parameters
        ----------
        surface : pygame.Surface
            Surface de la case.
        tile_size : int
            Taille de la case.
        """
        rng = random.Random(self.row * 1009 + self.col * 9176)

        dark_green = (45, 115, 45)
        light_green = (115, 190, 105)

        # Dessiner des brins d'herbe à différentes positions
        for _ in range(35):
            x = rng.randint(5, tile_size - 5)
            y = rng.randint(8, tile_size - 4)

            color = rng.choice([dark_green, light_green])

            pygame.draw.line(
                surface, color,
                (x, y), (x - 3, y - 6), 2
            )
            pygame.draw.line(
                surface, color,
                (x, y), (x + 2, y - 7), 2
            )

    def _draw_ice(
        self, surface: pygame.Surface, tile_size: int
    ) -> None:
        """
        Dessine des fissures et des reflets sur la glace.

        Parameters
        ----------
        surface : pygame.Surface
            Surface de la case.
        tile_size : int
            Taille de la case.
        """
        rng = random.Random(self.row * 1009 + self.col * 9176)

        crack_color = (140, 195, 225)
        shine_color = (245, 250, 255)

        # Dessiner de petites fissures
        for _ in range(10):
            x = rng.randint(5, tile_size - 18)
            y = rng.randint(5, tile_size - 18)

            pygame.draw.line(
                surface, crack_color,
                (x, y), (x + 12, y + 6), 1
            )
            pygame.draw.line(
                surface, crack_color,
                (x + 12, y + 6), (x + 16, y + 14), 1
            )

        # Ajouter des reflets lumineux
        for _ in range(12):
            x = rng.randint(4, tile_size - 8)
            y = rng.randint(4, tile_size - 8)

            pygame.draw.line(
                surface, shine_color,
                (x, y), (x + 5, y), 2
            )

    def _draw_dirt(
        self, surface: pygame.Surface, tile_size: int
    ) -> None:
        """
        Dessine des grains et des petits cailloux sur la terre.

        Parameters
        ----------
        surface : pygame.Surface
            Surface de la case.
        tile_size : int
            Taille de la case.
        """
        rng = random.Random(self.row * 1009 + self.col * 9176)

        dark_brown = (105, 65, 40)
        light_brown = (185, 140, 95)

        # Ajouter des grains de terre
        for _ in range(45):
            x = rng.randint(2, tile_size - 3)
            y = rng.randint(2, tile_size - 3)

            color = rng.choice([dark_brown, light_brown])

            pygame.draw.circle(
                surface, color, (x, y), 1
            )

        # Ajouter quelques petits cailloux
        for _ in range(8):
            x = rng.randint(5, tile_size - 6)
            y = rng.randint(5, tile_size - 6)

            pygame.draw.circle(
                surface, dark_brown, (x, y), 3
            )
            pygame.draw.circle(
                surface, light_brown, (x - 1, y - 1), 1
            )

    def _draw_road(
        self, surface: pygame.Surface, tile_size: int
    ) -> None:
        """
        Dessine une texture granuleuse sur la route.

        Parameters
        ----------
        surface : pygame.Surface
            Surface de la case.
        tile_size : int
            Taille de la case.
        """
        rng = random.Random(self.row * 1009 + self.col * 9176)

        dark_gray = (78, 78, 78)
        light_gray = (125, 125, 125)

        # Ajouter de petits grains pour imiter l'asphalte
        for _ in range(65):
            x = rng.randint(1, tile_size - 2)
            y = rng.randint(1, tile_size - 2)

            color = rng.choice([dark_gray, light_gray])

            pygame.draw.circle(
                surface, color, (x, y), 1
            )