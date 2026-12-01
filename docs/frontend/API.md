# 前端接口文档（AgentScope 最小智能体）

前端通过 Vite 开发服务器代理调用后端接口，浏览器里只写相对路径 `/api/...`。

代理配置见 `frontend/vite.config.js`：

```js
'/api': 'http://127.0.0.1:8000'
```

## 调用方式

封装位置：`frontend/src/api.js`

```js
sendChat(message, history) -> Promise<string>
```

内部请求：

```http
POST /api/chat
Content-Type: application/json
```

请求体（与后端 `docs/backend/API.md` 完全一致）：

```json
{
  "message": "你好",
  "history": [
    { "role": "user", "content": "上一轮的问题" },
    { "role": "assistant", "content": "上一轮的回答" }
  ]
}
```

成功响应：

```json
{
  "reply": "你好！我是智能助手。"
}
```

前端只取 `reply` 字段显示。

## 历史消息维护

`App.vue` 中的 `messages` 数组是会话历史来源：

- `role` 为 `user` 或 `assistant`；
- 发送新消息前，把当前历史映射成接口要求的 `[{ role, content }]`；
- 后端返回后，把助手回复追加到 `messages`。

顺序要求：从早到晚，与后端接口约定一致。

## 错误处理

- 非 2xx 响应会读取 `detail` 字段并抛出错误；
- 错误信息展示在页面顶部红色区域；
- 请求期间禁用发送按钮，避免重复提交。
