import json
import socket
from threading import Thread
from scripts.settings import *


# Класс сервера
class Server:
    def __init__(self, address, max_connections):
        # Создаём сокет
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Запускаем сервер от заданного адреса
        self.socket.bind(address)
        # Максимальное количество игроков
        self.max_players = max_connections
        # Список игроков на сервере
        self.players = []
        # Id игроков
        self.player_id = 0
        # Устанавливаем максимальное кол-во прослушиваний на сервере
        self.socket.listen(self.max_players)

    # Основной поток сервера
    def listen(self):
        while True:
            # Проверяем не превышен ли лимит
            if len(self.players) < self.max_players:
                # Одобряем подключение, получаем взамен адрес и другую информацию о клиенте
                connect, address = self.socket.accept()
                # Выводим информацию о новом подключение
                print('New connection', address)
                # Запускаем в новом потоке проверку действий игрока
                Thread(target=self.handle_client, args=(connect,)).start()

    # Взаимодействие с игроком
    def handle_client(self, connect):
        # Настраиваем стандартные данные для игрока
        player = {
            'id': self.player_id,
            'pos': 0,
            'rot': 0,
            'name': '',
        }
        # Увеличиваем id
        self.player_id += 1
        # Добавляем в список игроков
        self.players.append(player)
        # Переменная для цикла
        run = True
        while run:
            # Ждём запросов от клиента
            data = connect.recv(1024)
            # Если запросы перестали поступать, то отключаем игрока от сервера
            if not data:
                run = False
            # Загружаем все запросы
            requests = json.loads(f"[{data.decode('utf-8').replace('}{', '},{')}]")
            # Просматриваем все запросы
            for data in requests:
                # Запрос на получение игроков на сервере
                if data['request'] == 'get_players':
                    connect.sendall(bytes(json.dumps({
                        'response': self.players
                    }), 'UTF-8'))
                # Запрос на получение id
                if data['request'] == 'get_id':
                    connect.sendall(bytes(json.dumps({
                        'response': player['id']
                    }), 'UTF-8'))
                # Запрос на обновление положения
                if data['request'] == 'update_position':
                    player['pos'] = data['pos']
                    player['rot'] = data['rot']
                    player['name'] = data['name']
                # Запрос на отключение
                if data['request'] == 'disconnect':
                    run = False
        # Если игрок вышел или его выкинуло с сервера, то удалить
        print('Disconnect', player['id'])
        self.players.remove(player)


if __name__ == "__main__":
    server = Server((HOST, PORT), MAX_PLAYERS)
    server.listen()
