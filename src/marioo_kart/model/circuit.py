from model.road_tile import RoadTile
from constants import TILE_SIZE


class Circuit:
    """Représente un circuit composé d'une grille de cases."""

    def __init__(self, grid: list[list[RoadTile]], name: str):
        """
        Initialise un circuit avec sa grille et son nom.

        Parameters
        ----------
        grid : list[list[RoadTile]]
            Grille contenant les cases du circuit.
        name : str
            Nom du circuit.
        """
        self.name = name
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """
        Retourne la case située aux coordonnées indiquées.

        Parameters
        ----------
        col : int
            Indice de la colonne.
        row : int
            Indice de la ligne.

        Returns
        -------
        RoadTile | None
            Case trouvée, ou None si les coordonnées sont hors de la grille.
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """
        Retourne la case correspondant à une position en pixels.

        Parameters
        ----------
        px : float
            Position horizontale en pixels.
        py : float
            Position verticale en pixels.

        Returns
        -------
        RoadTile | None
            Case correspondante, ou None si la position est hors du circuit.
        """
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """
        Calcule la largeur totale du circuit en pixels.

        Returns
        -------
        int
            Largeur du circuit en pixels.
        """
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """
        Calcule la hauteur totale du circuit en pixels

        Returns
        -------
        int
            Hauteur du circuit en pixels.
        """
        return self.rows * TILE_SIZE