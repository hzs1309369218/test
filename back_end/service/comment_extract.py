"""
:处理具体博文评论数据的请求
@author: guanxijing
* @date 2021/8/25 17:36
"""

import sys, os
# 修复：正确配置项目根目录，确保celery_task能被导入
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))  # 指向back_end目录
sys.path.insert(0, BASE_DIR)

import asyncio
import signal
import requests
import re
from motor.motor_asyncio import AsyncIOMotorDatabase
from celery_task.config import mongo_conf  # 现在能正确找到celery_task
from celery_task import celeryapp
from dependencise import get_mongo_db


async def get_comment_task_id(tag_task_id: str, weibo_id: str, mongo: AsyncIOMotorDatabase):
    comment_task_collection = mongo[mongo_conf.COMMENT_TASK]
    comment_task = await comment_task_collection.find_one({'tag_task_id': tag_task_id, 'weibo_id': weibo_id})
    if comment_task:
        return comment_task.get('tag_comment_task_id')


async def getWeiboById(tag_task_id: str, weibo_id: str, mongo_db: AsyncIOMotorDatabase):
    result = await mongo_db[mongo_conf.COMMENT_TASK].find_one({"tag_task_id": tag_task_id, "weibo_id": weibo_id})
    if result:
        return result['detail']
    return None


async def getByTendencyId(comment_task_id, mongo_db: AsyncIOMotorDatabase):
    item = await mongo_db[mongo_conf.COMMENT_TENDENCY].find_one({"tag_comment_task_id": comment_task_id})
    if item:
        item.pop("_id")
    else:
        raise ValueError("未找到对应的趋势数据")
    data_time = []
    data_count = []
    for i in item["data"]:
        if i:
            data_time.append(i["key"])
            data_count.append(i["doc_count"])
    data = {"data_time": data_time, "data_count": data_count}
    item["data"] = data
    return item


async def getByCloudId(comment_task_id, mongo_db: AsyncIOMotorDatabase):
    item = await mongo_db[mongo_conf.COMMENT_CLOUD].find_one({"tag_comment_task_id": comment_task_id})
    if item:
        item.pop("_id")
    return item


async def getByClusterId(comment_task_id, mongo_db: AsyncIOMotorDatabase):
    item = await mongo_db[mongo_conf.COMMENT_CLUSTER].find_one({"tag_comment_task_id": comment_task_id})
    if item:
        item.pop("_id")
    print(item)
    return item


async def getTypeByClusterId(comment_task_id: str, mongo_db: AsyncIOMotorDatabase):
    item = await mongo_db[mongo_conf.COMMENT_CLUSTER].find_one({"tag_comment_task_id": comment_task_id})
    if not item:
        return []
    item.pop("_id")
    result = []
    for i in item['data']:
        key_count = {
            'key': item['data'][i]['key'],
            'doc_count': len(item['data'][i]['id'])
        }
        result.append(key_count)
    return result


async def getKeyNode(comment_task_id: str, mongo_db: AsyncIOMotorDatabase):
    item = await mongo_db[mongo_conf.COMMENT_NODE].find_one({"tag_comment_task_id": comment_task_id})
    return item['data'] if item else None


async def get_tree_data(comment_task_id: str, mongo_db: AsyncIOMotorDatabase):
    try:
        data = await mongo_db[mongo_conf.COMMENT_TREE].find_one({'tag_comment_task_id': comment_task_id})
        if data:
            editJson(data['data'])
            return {'tag_comment_task_id': data['tag_comment_task_id'], 'data': data['data']}
        return {"error": "未找到树结构数据"}
    except Exception as e:
        return {"error": str(e)}


async def deleteTask(tag_task_id, mongo_db: AsyncIOMotorDatabase):
    comment_task_coll = mongo_db[mongo_conf.COMMENT_TASK]
    result_cursor = comment_task_coll.find({'tag_task_id': tag_task_id})

    comment_task_id_list = []
    celery_task_id_list = []
    async for doc in result_cursor:
        comment_task_id_list.append(doc['tag_comment_task_id'])
        celery_task_id_list.append(doc['celery_id'])

    await comment_task_coll.delete_many({'tag_task_id': tag_task_id})

    for comment_task_id, celery_task_id in zip(comment_task_id_list, celery_task_id_list):
        query = {'tag_comment_task_id': comment_task_id}
        await mongo_db[mongo_conf.COMMENT_CLOUD].delete_one(query)
        await mongo_db[mongo_conf.COMMENT_CLUSTER].delete_one(query)
        await mongo_db[mongo_conf.COMMENT_NODE].delete_one(query)
        await mongo_db[mongo_conf.COMMENT_REPOSTS].delete_many(query)
        await mongo_db[mongo_conf.COMMENT_TENDENCY].delete_one(query)
        await mongo_db[mongo_conf.COMMENT_TREE].delete_one(query)

        await asyncio.to_thread(
            celeryapp.control.revoke,
            celery_task_id,
            terminate=True,
            signal=signal.CTRL_C_EVENT
        )


def editJson(item):
    children_list = [i for i in item.get("children", {}).values()]
    item["children"] = children_list
    item["name"] = item.pop("user_name", "")
    item["value"] = item.pop("content", "")
    item.pop("user_id", None)
    for child in item["children"]:
        editJson(child)


async def main():
    mongo_db_generator = get_mongo_db()
    try:
        mongo_db = await mongo_db_generator.__anext__()
    except StopAsyncIteration:
        raise ValueError("get_mongo_db() 未返回有效的MongoDB数据库对象")

    await deleteTask('2a135572805cd578edb880394348cbe6', mongo_db)


if __name__ == '__main__':
    asyncio.run(main())