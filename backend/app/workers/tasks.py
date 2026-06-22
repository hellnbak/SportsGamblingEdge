from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.demo_heartbeat")
def demo_heartbeat():
    return {"ok": True, "message": "worker alive"}
