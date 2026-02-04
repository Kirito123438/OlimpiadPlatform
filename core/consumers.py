import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

class PVPConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Достаем ID матча из URL (маршрут: ws/pvp/ID/)
        self.match_id = self.scope['url_route']['kwargs'].get('match_id')
        self.user = self.scope["user"]

        # Если пользователь не авторизован или нет ID матча — сбрасываем
        if not self.user.is_authenticated or not self.match_id:
            await self.close()
            return

        self.group_name = f'pvp_{self.match_id}'

        # Присоединяемся к группе матча
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Удаляем канал из группы при отключении
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        Обработка входящих данных от фронтенда (JS)
        """
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        action = data.get('action')

        if action == 'solve':
            # Рассылаем всем участникам группы уведомление о победителе
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'match_status',
                    'winner': self.user.username,
                    'message': 'Задача решена!'
                }
            )

    async def match_status(self, event):
        """
        Метод-обработчик события 'match_status'
        """
        # Отправляем данные в WebSocket (клиенту)
        await self.send(text_data=json.dumps({
            'winner': event['winner'],
            'message': event.get('message', '')
        }))

    # Здесь можно добавить метод для обновления рейтинга в БД через @database_sync_to_async
