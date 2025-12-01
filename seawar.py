import random

class WrongDirectionException(Exception):
    def __init__(self, value):
        self.value = value
class OutOfBoardException(Exception):
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return 'Ошибка! Вы вышли за границы поля!'
class NeighbourNearbyException(Exception):
    def __init__(self, value):
        self.value = value
class OccupiedPlaceException(Exception):
    def __init__(self, value):
        self.value = value
class SecondTryException(Exception):
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return 'Ошибка! Вы уже делали ход в эту точку!'

class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    def __repr__(self):
        return f'Dot({self.x}, {self.y})'

class Ship:
    def __init__(self, length, bow, direction):
        self.length = length
        self.bow = bow
        self.direction = direction
        self.lives = self.length

    def dots(self):
        ship_dots = []
        for i in range(self.length):
            if self.direction == 0:
                crn_x = self.bow.x + i
                crn_y = self.bow.y
            elif self.direction == 1:
                crn_x = self.bow.x
                crn_y = self.bow.y + i
            else:
                raise WrongDirectionException
            ship_dots.append(Dot(crn_x, crn_y))
        return ship_dots

class Board:
    def __init__(self, hid, alive_ships=7, size=6):
        self.hid = hid
        self.alive_ships = alive_ships
        self.size = size
        self.list_ships = []
        self.board = [['O' for _ in range(size)] for _ in range(size)]

    def out(self, x, y):
        if (x < 0 or x >= self.size) or (y < 0 or y >= self.size):
            return True
        else:
            return False

    def add_ship(self, ship):
        ship_dots = ship.dots()
        for d in ship_dots:
            if self.out(d.x, d.y):
                raise OutOfBoardException(d)
            if self.board[d.x][d.y] != 'O':
                raise OccupiedPlaceException(d)
            for nx, ny in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, -1)]:
                x = d.x + nx
                y = d.y + ny
                if not self.out(x, y):
                    if self.board[x][y] == '■':
                        raise NeighbourNearbyException(d)
        for d in ship_dots:
            self.board[d.x][d.y] = '■'
        self.list_ships.append(ship)

    def contour(self, ship):
        for dot in ship.dots():
            for nx, ny in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
                dx = dot.x + nx
                dy = dot.y + ny
                if not self.out(dx, dy):
                    if self.board[dx][dy] == 'O':
                        self.board[dx][dy] = 'T'

    def shot(self, x, y):
        if self.out(x, y):
            raise OutOfBoardException(Dot(x, y))
        if self.board[x][y] == 'T' or self.board[x][y] == 'X':
            raise SecondTryException(Dot(x, y))
        for ship in self.list_ships:
            if Dot(x, y) in ship.dots():
                self.board[x][y] = 'X'
                ship.lives -= 1
                if ship.lives > 0:
                    print('Ранен!')
                elif ship.lives == 0:
                    print('Убит!')
                    self.contour(ship)
                    self.list_ships.remove(ship)
                    self.alive_ships -= 1
                return True
        self.board[x][y] = 'T'
        print('Мимо!')
        return False

    def show_board(self, hid=False):
        start_line = ' |'
        for i in range(self.size):
            start_line += f'{str(i+1)}|'
        print(start_line)
        for i in range(self.size):
            row = []
            for el in self.board[i]:
                if hid and el == '■':
                    row.append('O')
                else:
                    row.append(el)
            print(f'{i+1}|' + '|'.join(row) + '|')

class Player:
    def __init__(self):
        self.board = Board(False)
        self.enemy_board = None

    def ask(self):
        raise NotImplementedError()

    def move(self):
        while True:
            try:
                x, y = self.ask()
                hit = self.enemy_board.shot(x, y)
            except (OutOfBoardException, SecondTryException) as e:
                print(e)
            else:
                return hit

class User(Player):
    def ask(self):
        while True:
            try:
                x = int(input('Выстрел по строке: '))-1
                y = int(input('Выстрел по столбику: '))-1
                if 0 <= x < 6 and 0 <= y < 6:
                    return x, y
                else:
                    print('Ошибка! Введите число от 1 до 6')
            except ValueError:
                print('Ошибка! Введите число от 1 до 6!')

    def __str__(self):
        return 'Игрок'

class AI(Player):
    def ask(self):
        x = random.randint(0,5)
        y = random.randint(0,5)
        return x, y

    def __str__(self):
        return 'AI'

class Game:
    def __init__(self):
        self.player_user = User()
        self.player_ai = AI()

        self.player_user.enemy_board = self.player_ai.board
        self.player_ai.enemy_board = self.player_user.board

    def random_board(self, board):
        length_ships = [3, 2, 2, 1, 1, 1, 1]
        for length in length_ships:
            while True:
                x, y = random.randint(0,5), random.randint(0,5)
                direction = random.randint(0,1)
                ship = Ship(length, Dot(x, y), direction)
                try:
                    board.add_ship(ship)
                except (NeighbourNearbyException, OccupiedPlaceException, OutOfBoardException):
                    continue
                else:
                    break

    def greeting(self):
        print('Приветсвую тебя, Игрок! В игре реализовано автоматическое расставление кораблей, поэтому тебе нужно будет\n'
              'только стрелять по ним. Сначала игра попросит номер строки, затем номер столбика. В обоих случаях нужно\n'
              'вводить только число от 1 до 6. Также, запрещается пытаться стрелять в одну и ту же точку два раза\n')

    def loop(self):
        self.random_board(self.player_user.board)
        self.random_board(self.player_ai.board)

        turn, other = self.player_user, self.player_ai
        while True:
            print(f'Ходит {turn}')
            print('Ваша доска:')
            self.player_user.board.show_board()
            print('Доска противника:')
            self.player_user.enemy_board.show_board(hid=True)

            hit = turn.move()
            if other.board.alive_ships == 0:
                print(f'{turn} оказался точнее и победил!')
                print(f'Ваша доска:')
                self.player_user.board.show_board()
                print(f'Доска противника:')
                self.player_user.enemy_board.show_board()
                break

            if hit:
                continue
            else:
                turn, other = other, turn

    def start(self):
        self.greeting()
        self.loop()

game = Game()
game.start()