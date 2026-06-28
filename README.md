# 猜数字游戏演示

一个用于演示前后端通信的基础猜数字游戏：Python FastAPI 后端 + 纯 HTML/CSS/JavaScript 前端。

## 功能

- 后端随机生成 1–100 之间的整数
- 前端通过 REST API 提交猜测并获取反馈（太大 / 太小 / 猜中 / 次数用尽）
- 支持 Swagger 文档手动测试 API
- 包含 pytest 单元测试与集成测试

## 环境要求

- Python 3.10+
- 现代浏览器（Chrome、Edge、Firefox 等）

## 安装

```bash
cd backend
pip install -r requirements.txt
```

## 启动

### 方式一：单端口（推荐）

后端同时托管前端静态文件，访问一个地址即可：

```bash
cd backend
uvicorn main:app --reload --port 8000
```

浏览器打开：<http://127.0.0.1:8000>

### 方式二：前后端分离

1. 启动后端：

```bash
cd backend
uvicorn main:app --reload --port 8000
```

2. 用 VS Code Live Server 或其他静态服务器打开 `frontend/index.html`（通常为 `http://127.0.0.1:5500`）。

后端已配置 CORS，允许来自 Live Server 的跨域请求。

## API 文档

启动后端后访问：<http://127.0.0.1:8000/docs>

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/game/start` | 开始新游戏 |
| GET | `/api/game/{game_id}` | 查询游戏状态 |
| POST | `/api/game/{game_id}/guess` | 提交猜测 |

## 运行测试

```bash
cd backend
pytest tests -v
```

测试覆盖：

- 游戏逻辑：随机数范围、太大/太小/猜中/次数用尽
- API 集成：完整 start → guess → win/lose 流程、404 与 400 错误

## 项目结构

```
test/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── schemas.py           # 请求/响应模型
│   ├── game/
│   │   ├── logic.py         # 游戏逻辑
│   │   └── store.py         # 内存会话存储
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/
│       ├── api.js
│       └── app.js
└── README.md
```

## 游戏流程

1. 点击「开始新游戏」→ 后端创建会话并返回 `game_id`
2. 输入数字并提交 → 后端比较并返回反馈
3. 猜中或次数用尽 → 游戏结束，可重新开始
