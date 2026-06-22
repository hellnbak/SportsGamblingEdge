from celery import Celery

from app.config import settings

celery_app = Celery("sports_edge", broker=settings.redis_url, backend=settings.redis_url, include=["app.workers.tasks"])
celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {"demo-heartbeat-every-minute": {"task": "app.workers.tasks.demo_heartbeat", "schedule": 60.0}}
