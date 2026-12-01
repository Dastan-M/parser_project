import os
import redis
from rq import Worker, Queue

listen = ['default']
redis_url = os.getenv('REDIS_URL', 'redis://redis:6379/0')

if __name__ == '__main__':
    # 1. Создаем соединение с Redis
    redis_conn = redis.from_url(redis_url)

    # 2. Создаем очереди, передавая им соединение
    queues = [Queue(name, connection=redis_conn) for name in listen]

    # 3. Создаем воркер, передавая ему очереди и соединение
    worker = Worker(queues, connection=redis_conn)

    print(f"Воркер запущен. Слушает очереди: {', '.join(listen)}")

    # 4. Запускаем обработку
    worker.work()