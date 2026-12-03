class Race:
    """Gère les tours, les checkpoints, le chronomètre et le vainqueur."""

    def __init__(self) -> None:
        """Initialise les informations des deux joueurs et de la course."""
        self.laps: list[int] = [0, 0]
        self.checkpoints: list[int] = [0, 0]
        self.total_laps: int = 3
        self.total_checkpoints: int = 4
        self.winner: int | None = None
        self.elapsed_time: float = 0.0

    def update(self, dt: float) -> None:
        """
        Met à jour le chronomètre tant que la course n'est pas terminée.

        Parameters
        ----------
        dt : float
            Temps écoulé depuis la dernière mise à jour, en secondes.
        """
        if self.winner is None:
            self.elapsed_time += dt

    def pass_checkpoint(
        self,
        player: int,
        checkpoint_number: int
    ) -> None:
        """
        Valide un checkpoint uniquement s'il est franchi dans le bon ordre.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2).
        checkpoint_number : int
            Numéro du checkpoint franchi.
        """
        if self.winner is not None:
            return

        index = player - 1

        if checkpoint_number == self.checkpoints[index] + 1:
            self.checkpoints[index] += 1

    def pass_finish_line(self, player: int) -> None:
        """
        Valide un tour si les quatre checkpoints ont été franchis.

        Réinitialise les checkpoints après chaque tour valide.
        Déclare le joueur vainqueur lorsqu'il termine trois tours.

        Parameters
        ----------
        player : int
            Numéro du joueur qui franchit la ligne d'arrivée (1 ou 2).
        """
        if self.winner is not None:
            return

        index = player - 1

        if self.checkpoints[index] == self.total_checkpoints:
            self.laps[index] += 1
            self.checkpoints[index] = 0

            if self.laps[index] >= self.total_laps:
                self.winner = player
