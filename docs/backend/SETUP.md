# 后端启动说明

## 目录结构

```
backend/
├── .env                 # 本地密钥配置，已加入 .gitignore，禁止提交
├── .env.example         # 配置模板，可提交
├── requirements.txt
└── app/
    ├── __init__.py
    ├── config.py        # 读取环境变量
    ├── schemas.py       # 请求/响应模型
    ├── agent.py         # AgentScope 智能体构建与消息转换
    ├── service.py       # 业务层
    └── main.py          # FastAPI 入口
```

## 环境准备

需要 Python 3.12+。

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
```

## 配置模型

复制模板并填写：

```powershell
copy backend\.env.example backend\.env
```

`backend/.env` 内容格式：

```env
LLM_MODEL=liheroAI-mini
LLM_BASE_URL=http://10.0.3.131:53003/v1
LLM_API_KEY=your-api-key
```

安全要求：

- `.env` 已被 `.gitignore` 忽略，不要提交、不要贴到聊天或文档里；
- 对外仓库只保留 `.env.example`；
- 密钥只在本地开发或服务端环境变量中存在。

## 启动服务

```powershell
backend\.venv\Scripts\uvicorn app.main:app --app-dir backend --reload --port 8000
```

启动后：

- 健康检查：`http://127.0.0.1:8000/api/health`
- 接口文档：`http://127.0.0.1:8000/docs`
- 聊天接口：`POST http://127.0.0.1:8000/api/chat`

接口契约见 [API.md](./API.md)。
