
"""Case du circuit : sa position, son terrain et son bloc."""

import pygame

from constants import TILE_SIZE
from model.terrain import Terrain, Wall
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
