
"""État du jeu : circuits, voitures et règles de la course."""

import math

from constants import (
    BOOST_DURATION,
    CAR_HEIGHT,
    FPS,
    GRID_COLS,
    GRID_ROWS,
    TILE_SIZE,
    GameState,
)
from model.boost import Boost
from model.car import AgileCar, Car, SportCar
from model.checkpoint import Checkpoint
from model.circuit import Circuit
from model.finish_line import FinishLine
from model.race import Race
from model.road_tile import RoadTile
from model.start_block import StartBlock
from model.terrain import Dirt, Grass, Ice, Road, Void, Wall


class GameModel:
    """Gère les circuits, les voitures et les règles de la course."""

    def __init__(self) -> None:
        """Initialise le jeu et les données des deux joueurs."""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.race: Race = Race()
        # Compte à rebours avant le départ
        self.countdown = 3.0
        self.go_time = 0.0
        # Liste des voitures participant à la course
        # L'indice 0 correspond au joueur 1 et l'indice 1 au joueur 2
        self.cars: list[Car] = []
        self.last_blocks: list[str | None] = [None, None]

        # Dernière position de réapparition de chaque joueur
        self.last_checkpoint_positions: list[
            tuple[float, float] | None
        ] = [None, None]
        # Angle de chaque voiture quand elle a validé ce checkpoint :
        # elle roulait alors dans le bon sens du circuit
        self.last_checkpoint_angles: list[float] = [0.0, 0.0]

        self.circuit_names: list[str] = [
            "Circuit 1 (easy)",
            "Circuit 2 (medium)",
            "Circuit 3 (hard)"
        ]
        self.selected_index: int = 0
        # Modèle de voiture choisi par chaque joueur, indice dans
        # car_model_names (0 : équilibrée, 1 : rapide, 2 : agile)
        self.car_model_names: list[str] = ["Équilibrée", "Rapide", "Agile"]
        self.car_choices: list[int] = [0, 0]

    def load_circuit(self) -> None:
        """Construit le premier circuit et place ses blocs."""
        grid = []

        for row_idx in range(GRID_ROWS):
            row = []

            for col_idx in range(GRID_COLS):
                inside = (1 <= row_idx <= 10 and 1 <= col_idx <= 14)
                border = (
                    row_idx <= 3 or row_idx >= 8
                    or col_idx <= 3 or col_idx >= 12
                )

                if inside and border:
                    terrain = Road()
                else:
                    terrain = Grass()

                if 2 <= row_idx <= 3 and 5 <= col_idx <= 8:
                    terrain = Ice()
                elif 8 <= row_idx <= 9 and 4 <= col_idx <= 7:
                    terrain = Dirt()
                elif row_idx in (0, 11) and col_idx in (0, 15):
                    terrain = Void()

                # Créer une zone de vide au milieu du circuit
                if 5 <= row_idx <= 6 and 6 <= col_idx <= 9:
                    terrain = Void()

                # Ajouter un trou sur la route à droite du circuit
                if row_idx == 7 and col_idx == 12:
                    terrain = Void()

                # Placer quatre murs aux coins de la zone d'herbe
                if row_idx in (4, 7) and col_idx in (4, 11):
                    terrain = Wall()

                tile = RoadTile(col_idx, row_idx, terrain)
                row.append(tile)

            grid.append(row)

        # Checkpoints du premier circuit
        for row_idx in range(1, 4):
            grid[row_idx][10].block = Checkpoint(1)

        for col_idx in range(12, 15):
            grid[5][col_idx].block = Checkpoint(2)

        for row_idx in range(8, 11):
            grid[row_idx][9].block = Checkpoint(3)

        for col_idx in range(1, 4):
            grid[6][col_idx].block = Checkpoint(4)

        # Ligne d'arrivée
        for row_idx in range(1, 4):
            grid[row_idx][4].block = FinishLine()

        # Départs et boosts
        grid[1][3].block = StartBlock(1)
        grid[2][3].block = StartBlock(2)
        grid[1][11].block = Boost()
        grid[10][8].block = Boost()

        self.circuit = Circuit(grid=grid, name="Circuit 1")
        self.spawn_car()

    def load_second_circuit(self) -> None:
        """Construit le deuxième circuit avec plusieurs virages."""
        grid = []

        for row_idx in range(GRID_ROWS):
            row = []

            for col_idx in range(GRID_COLS):
                # Définir les différentes parties de la route
                top = 1 <= row_idx <= 3 and 1 <= col_idx <= 10
                left = 1 <= row_idx <= 7 and 1 <= col_idx <= 3
                middle_left = 5 <= row_idx <= 7 and 1 <= col_idx <= 6
                inner = 6 <= row_idx <= 10 and 4 <= col_idx <= 6
                bottom = 8 <= row_idx <= 10 and 4 <= col_idx <= 14
                right = 4 <= row_idx <= 10 and 12 <= col_idx <= 14
                middle = 4 <= row_idx <= 6 and 8 <= col_idx <= 14
                upper = 1 <= row_idx <= 6 and 8 <= col_idx <= 10

                # Placer la route sur le tracé
                if (
                    top or left or middle_left or inner
                    or bottom or right or middle or upper
                ):
                    terrain = Road()
                else:
                    terrain = Grass()

                # Ajouter la glace avant le premier checkpoint
                if 1 <= row_idx <= 3 and 5 <= col_idx <= 7:
                    terrain = Ice()

                # Ajouter une deuxième zone de glace avant C4
                if row_idx == 4 and 1 <= col_idx <= 3:
                    terrain = Ice()

                # Ajouter la terre autour du troisième checkpoint
                if 8 <= row_idx <= 10 and 8 <= col_idx <= 10:
                    terrain = Dirt()

                # Mettre du vide sur les bordures du circuit
                if row_idx in (0, GRID_ROWS - 1):
                    terrain = Void()

                if col_idx in (0, GRID_COLS - 1):
                    terrain = Void()

                # Créer une zone d'herbe au centre
                if 5 <= row_idx <= 6 and 4 <= col_idx <= 6:
                    terrain = Grass()

                # Ajouter les trous sur la partie inférieure droite
                if row_idx == 7 and 9 <= col_idx <= 11:
                    terrain = Void()

                if row_idx == 8 and col_idx == 11:
                    terrain = Void()

                # Ajouter les murs autour de la zone centrale
                if row_idx == 4 and 4 <= col_idx <= 7:
                    terrain = Wall()

                if 5 <= row_idx <= 7 and col_idx == 7:
                    terrain = Wall()

                if row_idx == 7 and col_idx == 8:
                    terrain = Wall()

                # Ajouter la case à la grille
                tile = RoadTile(col_idx, row_idx, terrain)
                row.append(tile)

            grid.append(row)

        # Checkpoint 1 : partie supérieure
        for row_idx in range(1, 4):
            grid[row_idx][8].block = Checkpoint(1)

        # Checkpoint 2 : partie droite
        for col_idx in range(12, 15):
            grid[6][col_idx].block = Checkpoint(2)

        # Checkpoint 3 : partie inférieure
        for row_idx in range(8, 11):
            grid[row_idx][8].block = Checkpoint(3)

        # Checkpoint 4 : partie gauche
        for col_idx in range(1, 4):
            grid[5][col_idx].block = Checkpoint(4)

        # Ligne d'arrivée
        for row_idx in range(1, 4):
            grid[row_idx][4].block = FinishLine()

        # Positions de départ des deux joueurs
        grid[2][2].block = StartBlock(1)
        grid[3][2].block = StartBlock(2)

        # Placer les boosts
        grid[2][7].block = Boost()
        grid[9][13].block = Boost()

        # Charger le deuxième circuit
        self.circuit = Circuit(grid=grid, name="Circuit 2")
        self.spawn_car()


    def load_third_circuit(self) -> None:
        """Construit le troisième circuit, « Le Serpent »."""
        # Construire le tracé de la route
        grid = []

        for row_idx in range(GRID_ROWS):
            row = []

            for col_idx in range(GRID_COLS):
                # Définir les différentes sections de la route
                top = 1 <= row_idx <= 2 and 1 <= col_idx <= 12

                right_top = (
                    2 <= row_idx <= 4 and 11 <= col_idx <= 13
                )

                upper_turn = (
                    4 <= row_idx <= 5 and 8 <= col_idx <= 13
                )

                center = (
                    5 <= row_idx <= 7 and 7 <= col_idx <= 9
                )

                lower_turn = (
                    7 <= row_idx <= 8 and 8 <= col_idx <= 13
                )

                right_bottom = (
                    8 <= row_idx <= 10 and 12 <= col_idx <= 14
                )

                bottom = (
                    9 <= row_idx <= 10 and 2 <= col_idx <= 14
                )

                left = (
                    2 <= row_idx <= 9 and 1 <= col_idx <= 3
                )

                # Déterminer si la case appartient au tracé
                is_road = (
                    top or right_top or upper_turn or center
                    or lower_turn or right_bottom or bottom or left
                )

                # Route sur le tracé, murs sur les autres cases
                if is_road:
                    terrain = Road()
                else:
                    terrain = Wall()

                # Définir les bordures et les terrains particuliers
                # Première ligne entièrement constituée de briques
                if row_idx == 0:
                    terrain = Wall()

                # Bordures inférieure et latérales en terrain vide
                elif (
                    row_idx == GRID_ROWS - 1
                    or col_idx in (0, GRID_COLS - 1)
                ):
                    terrain = Void()

                # Zone de glace
                elif 5 <= row_idx <= 6 and 1 <= col_idx <= 3:
                    terrain = Ice()

                # Zone de terre sur la partie inférieure
                elif row_idx in (9, 10) and 6 <= col_idx <= 10:
                    terrain = Dirt()

                # Ajouter les obstacles et les trous
                # Trous à éviter pendant la course
                if (row_idx, col_idx) in (
                    (2, 8),
                    (4, 10),
                    (7, 10),
                ):
                    terrain = Void()

                # Murs dans la partie supérieure
                if row_idx == 3 and 5 <= col_idx <= 8:
                    terrain = Wall()

                # Murs dans la partie centrale
                if row_idx == 6 and 10 <= col_idx <= 12:
                    terrain = Wall()

                # Murs dans la partie inférieure
                if row_idx == 8 and 5 <= col_idx <= 7:
                    terrain = Wall()

                # Remplacer le mur par de la route pour élargir le passage
                if row_idx == 8 and col_idx == 7:
                    terrain = Road()

                # Ajuster les zones restantes du circuit
                #Bande d'herbe à droite
                if col_idx == 14 and 1 <= row_idx <= 7:
                    terrain = Grass()

                # Prolonger le mur à droite de l'herbe
                if row_idx == 6 and col_idx == 15:
                    terrain = Wall()

                # Mur remplaçant l'ancien trou dans la terre
                if row_idx == 9 and col_idx == 7:
                    terrain = Wall()


                # Murs sur une partie de la dernière ligne
                if row_idx == 11 and 6 <= col_idx <= 10:
                    terrain = Wall()

                # Créer la case avec son terrain définitif
                tile = RoadTile(col_idx, row_idx, terrain)
                row.append(tile)

            grid.append(row)

        # Placer les blocs de course
        # Checkpoint 1 : partie supérieure
        for row_idx in range(1, 3):
            grid[row_idx][7].block = Checkpoint(1)

        # Checkpoint 2 : premier virage à droite
        for col_idx in range(11, 14):
            grid[3][col_idx].block = Checkpoint(2)

        # Checkpoint 3 : partie inférieure
        for row_idx in range(7, 11):
            grid[row_idx][11].block = Checkpoint(3)

        # Checkpoint 4 : retour à gauche
        for col_idx in range(1, 4):
            grid[7][col_idx].block = Checkpoint(4)

        # Ligne d'arrivée
        for row_idx in range(1, 3):
            grid[row_idx][4].block = FinishLine()

        # Positions de départ
        grid[1][2].block = StartBlock(1)
        grid[2][2].block = StartBlock(2)

        # Boosts
        grid[2][6].block = Boost()
        grid[5][11].block = Boost()
        grid[10][10].block = Boost()

        self.circuit = Circuit(grid=grid, name="Circuit 3")
        self.spawn_car()

    def start_race(self, circuit_index: int) -> None:
        """
        Sélectionne un circuit et démarre une nouvelle course.

        Parameters
        ----------
        circuit_index : int
            Indice du circuit choisi dans le menu (0, 1 ou 2).
        """
        self.selected_index = circuit_index

        if circuit_index == 0:
            self.load_circuit()

        elif circuit_index == 1:
            self.load_second_circuit()

        elif circuit_index == 2:
            self.load_third_circuit()

        else:
            raise ValueError("Indice de circuit invalide")

        self.race = Race()
        # Réinitialiser le compte à rebours à chaque course
        self.countdown = 3.0
        self.go_time = 0.0
        self.last_blocks = [None, None]
        self.state = GameState.RACING

    def spawn_car(self) -> None:
        """Place les voitures sur les blocs de départ du circuit."""
        # Vérifier qu'un circuit est chargé
        if self.circuit is None:
            return

        # Réinitialiser les voitures et leurs positions de départ
        self.cars = []
        self.last_checkpoint_positions = [None, None]
        self.last_checkpoint_angles = [0.0, 0.0]

        # Créer les voitures des deux joueurs
        for player in (1, 2):
            start_tile = None

            # Rechercher la case de départ du joueur
            for row in self.circuit.grid:
                for tile in row:
                    if (
                        isinstance(tile.block, StartBlock)
                        and tile.block.letter == str(player)
                    ):
                        start_tile = tile

            if start_tile is None:
                raise ValueError("Départ du joueur introuvable")

            # Calculer le centre de la case de départ
            x = (start_tile.col + 0.5) * TILE_SIZE
            y = (start_tile.row + 0.5) * TILE_SIZE

            self.cars.append(self.create_car(player, x, y))
            self.last_checkpoint_positions[player - 1] = (x, y)

        # Référence conservée pour le contrôleur et la vue
        self.car = self.cars[0]

    def change_car_choice(self, player: int, step: int) -> None:
        """Passe au modèle de voiture suivant ou précédent d'un joueur.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2).
        step : int
            1 pour le modèle suivant, -1 pour le précédent.
        """
        index = player - 1
        count = len(self.car_model_names)
        self.car_choices[index] = (self.car_choices[index] + step) % count

    def create_car(self, player: int, x: float, y: float) -> Car:
        """Crée la voiture du modèle choisi par le joueur.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2).
        x : float
            Position de départ en x, en pixels.
        y : float
            Position de départ en y, en pixels.

        Returns
        -------
        Car
            La voiture du modèle choisi.
        """
        choice = self.car_choices[player - 1]
        if choice == 1:
            return SportCar(player, x, y)
        if choice == 2:
            return AgileCar(player, x, y)
        return Car(player, x, y)

    def check_car_block(self, car: Car, player: int) -> None:
        """
        Applique l'effet du bloc sous la voiture.

        Parameters
        ----------
        car : Car
            Voiture à vérifier.
        player : int
            Numéro du joueur (1 ou 2).
        """
        if self.circuit is None:
            return

        index = player - 1
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)
        block = tile.block if tile is not None else None

        if isinstance(block, Checkpoint):
            block_id = f"C{block.number}"
        elif isinstance(block, FinishLine):
            block_id = "L"
        elif isinstance(block, Boost):
            block_id = "B"
        else:
            self.last_blocks[index] = None
            return

        if block_id == self.last_blocks[index]:
            return

        self.last_blocks[index] = block_id

        if isinstance(block, Checkpoint):
            # Conserver le nombre de checkpoints déjà validés
            previous_count = self.race.checkpoints[index]

            # Vérifier si le checkpoint est dans le bon ordre
            self.race.pass_checkpoint(player, block.number)

            # Mémoriser la position si le checkpoint est validé
            if self.race.checkpoints[index] > previous_count:
                self.last_checkpoint_positions[index] = (
                    (tile.col + 0.5) * TILE_SIZE,
                    (tile.row + 0.5) * TILE_SIZE
                )
                self.last_checkpoint_angles[index] = car.angle

        elif isinstance(block, FinishLine):
            self.race.pass_finish_line(player)

        elif isinstance(block, Boost):
            car.boost_time = BOOST_DURATION

    def check_car_wall(
        self,
        car: Car,
        previous_x: float,
        previous_y: float,
        previous_angle: float
    ) -> None:
        """
        Empêche une voiture de traverser un mur.

        Parameters
        ----------
        car : Car
            Voiture à vérifier après son déplacement.
        previous_x : float
            Position horizontale avant le déplacement.
        previous_y : float
            Position verticale avant le déplacement.
        previous_angle : float
            Orientation avant le déplacement.
        """
        if self.circuit is None:
            return

        # Calculer la position de l'avant et de l'arrière
        forward_x = math.cos(car.angle) * CAR_HEIGHT / 2
        forward_y = -math.sin(car.angle) * CAR_HEIGHT / 2

        # Vérifier le centre, l'avant et l'arrière
        points = [
            (car.x, car.y),
            (car.x + forward_x, car.y + forward_y),
            (car.x - forward_x, car.y - forward_y)
        ]

        for x, y in points:
            tile = self.circuit.get_tile_at_pixel(x, y)

            if tile is not None and tile.terrain.is_solid:
                # Restaurer la position et l'orientation
                car.x = previous_x
                car.y = previous_y
                car.angle = previous_angle

                # Arrêter la voiture après le contact
                car.vx = 0.0
                car.vy = 0.0
                return
                
    def respawn_at_checkpoint(self, player: int) -> None:
        """
        Replace une voiture au dernier checkpoint validé.

        Parameters
        ----------
        player : int
            Numéro du joueur à replacer (1 ou 2).
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        if player < 1 or player > len(self.cars):
            return

        index = player - 1

        position = self.last_checkpoint_positions[index]
        angle = self.last_checkpoint_angles[index]

        if position is None:
            return

        car = self.cars[index]

        car.respawn(position[0], position[1], angle)

        self.last_blocks[index] = None
    
    def check_car_void(self, car: Car, player: int) -> None:
        """
        Vérifie si une voiture est tombée dans le vide.

        Parameters
        ----------
        car : Car
            Voiture à vérifier.
        player : int
            Numéro du joueur (1 ou 2).
        """
        if self.circuit is None:
            return

        # Trouver la case sous la voiture
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        # Vérifier si la voiture est sortie du circuit
        if tile is None or tile.terrain.is_void:
            index = player - 1
            position = self.last_checkpoint_positions[index]
            angle = self.last_checkpoint_angles[index]

            # Replacer la voiture au dernier checkpoint, dans le bon sens
            if position is not None:
                car.respawn(position[0], position[1], angle)
                self.last_blocks[index] = None

    def update(self, dt: float = 1 / FPS) -> None:
        """
        Met à jour le compte à rebours et les voitures.

        Parameters
        ----------
        dt : float
            Temps écoulé depuis la dernière mise à jour.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        # Attendre la fin du compte à rebours
        if self.countdown > 0:
            self.countdown = max(0.0, self.countdown - dt)

            if self.countdown == 0:
                self.go_time = 0.7

            return

        # Afficher GO pendant un court instant
        if self.go_time > 0:
            self.go_time = max(0.0, self.go_time - dt)

        # Démarrer le chronomètre après le compte à rebours
        self.race.update(dt)

        # Mettre à jour chaque voiture
        for car in self.cars:
            previous_x = car.x
            previous_y = car.y
            previous_angle = car.angle

            tile = self.circuit.get_tile_at_pixel(car.x, car.y)

            if tile is not None and not tile.terrain.is_void:
                car.update(dt, tile.terrain)

            # Vérifier les collisions avec les murs
            self.check_car_wall(
                car, previous_x, previous_y, previous_angle
            )

            # Vérifier les chutes et les blocs
            self.check_car_void(car, car.player)
            self.check_car_block(car, car.player)
