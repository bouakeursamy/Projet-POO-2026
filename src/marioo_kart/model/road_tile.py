"""Case du circuit : sa position, son terrain et son bloc."""

import pygame
from constants import TILE_SIZE
from model.terrain import Terrain, Wall
from model.boost import Boost


class RoadTile:
    """Case du circuit, repérée par sa colonne et sa ligne."""

    def __init__(self, col: int, row: int, terrain: Terrain) -> None:
        """Initialise la position et le terrain de la case."""
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = None
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Renvoie l'image de la case, créée une seule fois."""
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill(self.terrain.color)

        # Dessiner un motif de briques lorsque la case est un mur
        if isinstance(self.terrain, Wall):

            # Couleur des joints entre les briques
            joint_color = (85, 35, 35)

            # Dimensions des briques
            brick_height = tile_size // 4
            brick_width = tile_size // 2

            # Dessiner les joints horizontaux
            for y in range(brick_height, tile_size, brick_height):
                pygame.draw.line(
                    surface, joint_color,
                    (0, y), (tile_size, y), 2
                )

            # Dessiner les joints verticaux en quinconce
            for line in range(4):

                # Décaler les joints une ligne sur deux
                offset = 0
                if line % 2 == 1:
                    offset = brick_width // 2

                for x in range(offset, tile_size, brick_width):
                    if x > 0:
                        pygame.draw.line(
                            surface, joint_color,
                            (x, line * brick_height),
                            (x, (line + 1) * brick_height), 2
                        )

        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        # Vérifier si cette case contient un boost
        if isinstance(self.block, Boost):

            # Dessiner un carré jaune au centre de la case
            size = tile_size // 2
            position = (tile_size - size) // 2

            pygame.draw.rect(
                surface,
                (255, 215, 0),
                (position, position, size, size),
                border_radius=5
            )

            # Écrire la lettre B en noir au centre du carré
            font = pygame.font.Font(None, tile_size // 2)
            text = font.render("B", True, (0, 0, 0))
            text_rect = text.get_rect(
                center=(tile_size // 2, tile_size // 2)
            )
            surface.blit(text, text_rect)

        self.sprite = surface
        return self.sprite
