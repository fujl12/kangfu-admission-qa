# 导入必要的库
from flask import Flask, request, jsonify, render_template
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

# 初始化一个 Flask 应用程序对象
app = Flask(__name__)

# 读取问题与答案数据
def load_qa_pairs(filename):
    """
    从指定文件中加载问答对。
    文件格式应为：问题::答案
    该部分使用 Python 的 文件读取语法（with open） 和 正则表达式模块 re，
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

# 使用 SentenceTransformer 模型进行文本嵌入
def get_sentence_embeddings(texts):
    """
    使用预训练的 SentenceTransformer 模型对文本进行嵌入。
    """
    # 使用多语言模型
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    embeddings = model.encode(texts, convert_to_tensor=True)
    return embeddings

# 简单的问答处理函数
def respond(question, qa_pairs, qa_embeddings):
    """
    根据用户问题返回最匹配的回答。
    使用余弦相似度计算问题与预加载问答对的相似度。
    """
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    question_embedding = model.encode([question], convert_to_tensor=True)
    
    # 计算余弦相似度
    similarities = torch.nn.functional.cosine_similarity(question_embedding, qa_embeddings)
    
    # 找到最相似的问题
    closest_index = torch.argmax(similarities).item()
    if similarities[closest_index].item() > 0.5:  # 调整阈值以适应需求
        return qa_pairs[closest_index][1]
    else:
        return "抱歉，我不明白你的问题。"

# 加载数据和预计算的嵌入
filename = 'kfdx_QA.txt'  # 确保文件路径正确
qa_pairs = load_qa_pairs(filename)
questions = [q for q, a in qa_pairs]

# 使用SentenceTransformer计算嵌入
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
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
    response = respond(user_question, qa_pairs, qa_embeddings)
    return jsonify({'response': response})

if __name__ == "__main__":
    # 启动 Flask 应用程序
    app.run(debug=True, port=5000)  # 确保后端运行在正确的端口