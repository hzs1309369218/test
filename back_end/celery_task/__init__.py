"""
: 任务处理层
@author: guanxijing
@time: 2021/7/19 20:01
"""
from config import *
from celery import Celery, platforms

# 关键修改：将 result_serializer=True 改为 result_serializer='json'，并补充 task_serializer
celeryapp = Celery(__name__,
                   broker='redis://localhost:6379/0',
                   backend='redis://localhost:6379/1',
                   task_serializer='json',  # 新增：任务参数序列化器
                   result_serializer='json'  # 修正：结果序列化器（原True改为'json'）
                   )

# 保持原有的任务发现配置不变
celeryapp.autodiscover_tasks(['celery_task.task', 'celery_task.tag_comment_task.task.task_schedule',
                              'celery_task.worker', 'celery_task.worker.task_schedule',
                              'celery_task.worker.start_comment_task'])

celeryapp.conf.update(
    result_expires=3600,  # 任务结果一小时内没人取就丢弃
)
platforms.C_FORCE_ROOT = True