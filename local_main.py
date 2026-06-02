# 导入必要的库
from flask import Flask, request, jsonify, render_template
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import torch
import os
import shutil

# 初始化一个 Flask 应用程序对象
app = Flask(__name__)

# 模型配置
MODEL_NAME = 'paraphrase-multilingual-MiniLM-L12-v2'
# 本地模型目录，用于离线加载模型
LOCAL_MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', MODEL_NAME)


# 读取问题与答案数据
def load_qa_pairs(filename):
    """
    从指定文件中加载问答对。
    文件格式应为：问题::答案
    该部分使用 Python 的文件读取语法（with open） 和 正则表达式模块 re
    """
    qa_pairs = []
    with open(filename, 'r', encoding='utf-8') as file:
        for line in file:
            if line.strip():  # 确保不是空行
                parts = re.split(r'::', line.strip(), maxsplit=1)
                if len(parts) == 2:
                    question, answer = parts
                    qa_pairs.append((question.strip(), answer.strip()))
                else:
                    print(f"Warning: Invalid line format: {line.strip()}")
    return qa_pairs


# 保存模型到本地
def save_model_locally(model_name):
    """
    将模型保存到本地目录，以便离线使用
    """
    try:
        # 确保目录存在
        os.makedirs(LOCAL_MODEL_DIR, exist_ok=True)

        # 临时加载模型，这会触发下载
        temp_model = SentenceTransformer(model_name)

        # 获取模型的缓存目录
        cache_dir = os.path.expanduser('~/.cache/huggingface/hub')
        model_cache_dir = os.path.join(cache_dir, f'models--sentence-transformers--{model_name}')

        if os.path.exists(model_cache_dir):
            # 查找最新的快照目录
            snapshots_dir = os.path.join(model_cache_dir, 'snapshots')
            if os.path.exists(snapshots_dir):
                snapshot_folders = [f for f in os.listdir(snapshots_dir) if
                                    os.path.isdir(os.path.join(snapshots_dir, f))]
                if snapshot_folders:
                    latest_snapshot = os.path.join(snapshots_dir, snapshot_folders[0])

                    # 复制模型文件到本地目录
                    for item in os.listdir(latest_snapshot):
                        src = os.path.join(latest_snapshot, item)
                        dst = os.path.join(LOCAL_MODEL_DIR, item)
                        if os.path.isfile(src):
                            shutil.copy2(src, dst)
                        elif os.path.isdir(src):
                            shutil.copytree(src, dst, dirs_exist_ok=True)

                    print(f"模型已保存到本地: {LOCAL_MODEL_DIR}")
                    return True

        # 如果上面的方法失败，直接保存模型
        temp_model.save(LOCAL_MODEL_DIR)
        print(f"模型已直接保存到本地: {LOCAL_MODEL_DIR}")
        return True
    except Exception as e:
        print(f"保存模型到本地时出错: {e}")
        return False


# 加载模型，优先使用本地模型
def load_model():
    """
    加载模型，优先从本地加载，如果本地没有则从在线加载并保存到本地
    """
    if os.path.exists(LOCAL_MODEL_DIR) and os.listdir(LOCAL_MODEL_DIR):
        print(f"从本地加载模型: {LOCAL_MODEL_DIR}")
        return SentenceTransformer(LOCAL_MODEL_DIR)
    else:
        print(f"本地模型不存在，从在线加载模型: {MODEL_NAME}")
        # 尝试保存模型到本地
        save_model_locally(MODEL_NAME)
        # 再次检查本地模型
        if os.path.exists(LOCAL_MODEL_DIR) and os.listdir(LOCAL_MODEL_DIR):
            return SentenceTransformer(LOCAL_MODEL_DIR)
        else:
            # 如果本地保存失败，直接使用在线模型
            return SentenceTransformer(MODEL_NAME)


# 使用 SentenceTransformer 模型进行文本嵌入
def get_sentence_embeddings(texts, model):
    """
    使用预训练的 SentenceTransformer 模型对文本进行嵌入。
    """
    embeddings = model.encode(texts, convert_to_tensor=True)
    return embeddings


# 简单的问答处理函数
def respond(question, qa_pairs, qa_embeddings, model):
    """
    根据用户问题返回最匹配的回答。
    使用余弦相似度计算问题与预加载问答对的相似度。
    """
    question_embedding = model.encode([question], convert_to_tensor=True)

    # 计算余弦相似度
    similarities = torch.nn.functional.cosine_similarity(question_embedding, qa_embeddings)

    # 找到最相似的问题
    closest_index = torch.argmax(similarities).item()
    if similarities[closest_index].item() > 0.5:  # 调整阈值以适应需求
        return qa_pairs[closest_index][1]
    else:
        return "抱歉，我不明白你的问题。"


# 加载模型
model = load_model()

# 加载数据和预计算的嵌入
filename = 'kfdx_QA.txt'  # 确保文件路径正确
qa_pairs = load_qa_pairs(filename)
questions = [q for q, a in qa_pairs]

# 使用SentenceTransformer计算嵌入
qa_embeddings = model.encode(questions, convert_to_tensor=True)


# 首页路由
@app.route('/')
def home():
    """
    渲染前端 HTML 文件。
    """
    return render_template('index.html')  # 修改为正确的前端文件名


# 处理问答请求
@app.route('/get_response', methods=['POST'])
def get_response():
    """
    接收前端发送的问题，并返回相应的回答。
    """
    data = request.get_json()
    user_question = data['question']
    response = respond(user_question, qa_pairs, qa_embeddings, model)
    return jsonify({'response': response})


if __name__ == "__main__":
    # 启动 Flask 应用程序
    app.run(debug=True, port=5000)  # 确保后端运行在正确的端口