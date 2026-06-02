# 康复大学招生智能问答系统

一个基于 Flask 和 SentenceTransformer 的招生问答系统。项目通过读取本地问答语料，使用多语言语义向量模型计算用户问题与已知问题之间的相似度，并返回最匹配的招生咨询答案。

建议 GitHub 仓库名：

```text
kangfu-admission-qa
```

## 项目简介

本项目面向康复大学招生咨询场景，提供一个简洁的网页问答界面。用户在前端输入招生相关问题后，后端会调用语义匹配模型，从本地问答知识库中检索最相近的问题，并返回对应答案。

系统适合用于课程设计、招生信息展示、智能客服原型或基于本地知识库的问答系统学习。

## 主要功能

- 提供基于网页的问答交互界面
- 支持从本地 `kfdx_QA.txt` 加载问答语料
- 使用 `paraphrase-multilingual-MiniLM-L12-v2` 进行中文语义向量匹配
- 通过余弦相似度查找最接近的问题
- 支持本地模型目录加载，减少重复下载模型的需求
- 提供历史问答记录展示

## 技术栈

- Python
- Flask
- SentenceTransformers
- PyTorch
- NumPy
- HTML / CSS / JavaScript

## 项目结构

```text
.
├── main.py                  # Flask 主程序，在线加载模型
├── local_main.py            # Flask 主程序，优先加载本地模型
├── kfdx_QA.txt              # 招生问答知识库
├── requirements.txt         # Python 依赖列表
├── result3.csv              # 项目相关数据文件
├── models/                  # 本地语义模型文件目录
├── static/                  # 静态资源
│   ├── background.png
│   ├── loading.gif
│   └── S W algorithm.py
└── templates/
    └── index.html           # 前端页面
```

## 环境要求

建议使用 Python 3.9 或更高版本。

在运行项目前，请先确认已经安装 Python：

```bash
python --version
```

## 安装依赖

进入项目目录后，建议先创建虚拟环境：

```bash
python -m venv .venv
```

Windows PowerShell 激活虚拟环境：

```bash
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```bash
pip install -r requirements.txt
```

## 运行项目

如果希望优先使用本地模型，推荐运行：

```bash
python local_main.py
```

也可以运行：

```bash
python main.py
```

启动成功后，在浏览器中访问：

```text
http://127.0.0.1:5000
```

## 问答语料格式

问答语料保存在 `kfdx_QA.txt` 中，每一行代表一组问答。推荐格式如下：

```text
问题::答案
```

示例：

```text
康复大学的学校代码是多少？::康复大学的学校代码是 14878。
```

如果需要扩展知识库，只需要继续按照相同格式添加新的问答即可。

## 工作原理

1. 后端启动时读取 `kfdx_QA.txt` 中的问答数据。
2. 系统提取所有问题文本，并使用 SentenceTransformer 转换为语义向量。
3. 用户在网页中提交问题。
4. 后端将用户问题转换为语义向量。
5. 使用余弦相似度计算用户问题与知识库问题之间的相似程度。
6. 当最高相似度超过阈值时，返回对应答案；否则返回无法理解的提示。

## 注意事项

- 首次运行模型时可能需要下载模型文件，耗时取决于网络环境。
- 如果使用 `local_main.py`，程序会优先尝试从 `models/` 目录加载本地模型。
- 如果准备上传到 GitHub，建议不要上传虚拟环境、缓存文件和个人配置文件。
- 如果模型文件过大，可以考虑使用 Git LFS，或者在 README 中说明模型下载方式。

## 后续优化方向

- 修复部分源码注释或页面文本的编码显示问题
- 增加后台管理页面，用于维护问答知识库
- 增加相似度分数展示，方便调试匹配效果
- 增加多轮对话能力
- 支持 CSV、Excel 或数据库形式的知识库
- 添加部署配置，支持云服务器或平台部署

## 许可证

本项目仅用于学习、课程设计和技术交流。如需公开发布，请根据实际情况补充合适的开源许可证。
