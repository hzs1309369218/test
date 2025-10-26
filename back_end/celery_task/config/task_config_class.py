"""
:配置类
@author: guanxijing
* @date 2021/8/12 20:29
"""
from pydantic_settings import BaseSettings
from typing import List

class CeleryConfig(BaseSettings):
    """
    celery 启动的相关配置
    """
    BROKER: str = 'redis://localhost:6379/0'
    BACKEND: str = 'redis://localhost:6379/1'


class MongoConfig(BaseSettings):
    """
    Mongo的相关配置
    """
    HOST: str = '127.0.0.1'
    PORT: int = 27017
    DB_NAME: str = 'test'

    # 话题任务数据库名称
    TASK: str = 'tag_task'
    BLOG: str = 'blog'
    CHARACTER: str = 'character_category'
    EVOLVE: str = 'tag_evolve'
    HOT: str = 'tag_hot'
    INTRODUCE: str = 'tag_introduce'
    RELATION: str = 'tag_relation_graph'
    RETWEET: str = 'tag_weibo_task'
    CLOUD: str = 'tag_word_cloud'
    USER: str = 'tag_user'

    # 评论任务数据库名称
    COMMENT_TASK: str = 'comment_task'
    COMMENT_REPOSTS: str = 'comment_reposts'
    COMMENT_CLOUD: str = 'comment_cloud'
    COMMENT_CLUSTER: str = 'comment_cluster'
    COMMENT_NODE: str = 'comment_node'
    COMMENT_TENDENCY: str = 'comment_tendency'
    COMMENT_TOPIC: str = 'comment_topic'
    COMMENT_TREE: str = 'comment_tree'


class ElasticSearchConfig(BaseSettings):
    """
    ES配置
    """
    ES_HOST: str = '127.0.0.1:9200'
    ES_SEARCH_INDEX: str = 'weibo'
    ES_TIMEOUT: int = 60                    # ← 改成 int
    LANG_TYPE: List[str] = ['zh', 'en']     # ← 引号补全
