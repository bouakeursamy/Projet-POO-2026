class Checkpoint:
    """Représente un point de passage à valider pendant la course."""

    def __init__(self, number: int) -> None:
        """
        Initialise un checkpoint avec son numéro.

        Parameters
        ----------
        number : int
            Numéro du checkpoint dans l'ordre du circuit.
        """
        self.letter = "C"
        self.number = number
