
"""Définit les différents types de terrains du circuit."""


class Terrain:
    """Représente un terrain et ses propriétés physiques."""

    def __init__(
        self,
        name: str,
        color: tuple[int, int, int],
        traction: float,
        drift_threshold: float,
        drift_friction: float
    ) -> None:
        """
        Initialise les propriétés physiques et visuelles du terrain.

        Parameters
        ----------
        name : str
            Nom du terrain.
        color : tuple[int, int, int]
            Couleur du terrain au format RGB.
        traction : float
            Coefficient utilisé pour l'accélération et le freinage.
        drift_threshold : float
            Seuil de déclenchement du dérapage.
        drift_friction : float
            Frottement appliqué pendant le dérapage.
        """
        self.name = name
        self.color = color
        self.traction = traction
        self.drift_threshold = drift_threshold
        self.drift_friction = drift_friction
        self.is_void = False
        self.is_solid = False


class Ice(Terrain):
    """Représente la glace, un terrain très glissant."""

    def __init__(self) -> None:
        """Initialise les propriétés de la glace."""
        super().__init__("glace", (180, 220, 255), 0.3, 30.0, 10.0)


class Road(Terrain):
    """Représente la route, un terrain à bonne adhérence."""

    def __init__(self) -> None:
        """Initialise les propriétés de la route."""
        super().__init__("route", (100, 100, 100), 1.0, 760.0, 560.0)


class Grass(Terrain):
    """Représente l'herbe, un terrain à adhérence réduite."""

    def __init__(self) -> None:
        """Initialise les propriétés de l'herbe."""
        super().__init__("herbe", (80, 160, 80), 0.6, 210.0, 150.0)


class Dirt(Terrain):
    """Représente la terre, un terrain à faible adhérence."""

    def __init__(self) -> None:
        """Initialise les propriétés de la terre."""
        super().__init__("terre", (150, 100, 60), 0.55, 120.0, 75.0)


class Void(Terrain):
    """Représente une zone vide qui provoque une réapparition."""

    def __init__(self) -> None:
        """Initialise les propriétés du vide."""
        super().__init__("vide", (20, 20, 30), 0.0, 0.0, 0.0)
        self.is_void = True


class Wall(Terrain):
    """Représente un mur infranchissable."""

    def __init__(self) -> None:
        """Initialise les propriétés du mur."""
        super().__init__("mur", (170, 70, 70), 0.0, 0.0, 0.0)
        self.is_solid = True
