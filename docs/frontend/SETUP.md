# 前端启动说明

## 技术栈

- Vue 3
- Vite 6
- 原生 `fetch`，无额外 HTTP 库

## 目录结构

```
frontend/
├── index.html
├── package.json
├── vite.config.js
└── src/
    ├── main.js
    ├── api.js        # 后端接口封装
    └── App.vue       # 最小聊天界面
```

## 安装与运行

需要 Node.js 20+。

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

开发服务器默认地址：`http://127.0.0.1:5173`

生产构建：

```powershell
npm --prefix frontend run build
```

构建产物在 `frontend/dist/`，已被 `.gitignore` 忽略。

## 前置条件

前端只负责界面和会话历史展示，必须先启动后端：

```powershell
backend\.venv\Scripts\uvicorn app.main:app --app-dir backend --reload --port 8000
```

接口契约见 [API.md](./API.md)，与后端文档保持同一字段定义。
