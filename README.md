# Ollama Web Interface

基于 FastAPI 和 Ollama 的可视化聊天机器人网页应用。

## 功能特性

- 🎯 **实时聊天**：支持通过 WebSocket 进行实时对话，实现消息流式响应
- 🤖 **多模型支持**：可切换不同的 Ollama 模型
- 💾 **本地存储**：聊天历史记录自动保存到浏览器 localStorage
- 📱 **响应式设计**：适配桌面、平板和手机设备
- ⚡ **性能优化**：消息流式展示，避免长时间等待
- 🎨 **现代 UI**：使用 Tailwind CSS 和 Font Awesome 打造美观界面

## 技术栈

- **后端**：FastAPI + Python
- **前端**：HTML5 + JavaScript + Tailwind CSS
- **通信**：WebSocket
- **本地模型**：Ollama

## 环境要求

- Python 3.10+
- Ollama 本地服务（需预先安装并运行）

## 安装步骤

### 1. 安装依赖

```bash
# 使用 uv 安装依赖
uv sync

# 或者使用 pip 安装
pip install -r requirements.txt
```

### 2. 运行 Ollama 服务

确保 Ollama 已安装并运行在默认端口（11434）：

```bash
# 启动 Ollama 服务
ollama serve
```

### 3. 启动应用

```bash
# 使用 uv 启动
uv run python main.py

# 或者直接运行
python main.py
```

应用将在 `http://localhost:8080` 启动。

## 使用说明

### 基本操作

1. **发送消息**：在输入框中输入问题，点击发送按钮或按 Enter 键发送
2. **切换模型**：点击右上角的模型选择按钮，选择不同的模型
3. **清除聊天**：点击右上角的清除按钮，清空聊天记录
4. **滚动到底部**：点击右下角的箭头按钮，快速滚动到最新消息

### 键盘快捷键

- `Enter`：发送消息
- `Shift + Enter`：换行

## 项目结构

```
ollama_web_135/
├── main.py              # 主应用文件
├── pyproject.toml       # 项目依赖配置
├── README.md           # 项目说明文档
├── requirements.txt    # 依赖列表
├── start.sh            # 启动脚本
├── templates/          # HTML 模板目录
│   └── index.html      # 主页面模板
└── static/             # 静态文件目录
```

## 配置说明

### 环境变量

- `OLLAMA_BASE_URL`：Ollama 服务地址（默认：http://localhost:11434）
- `DEFAULT_MODEL`：默认使用的模型（默认：llama3.1:latest）

### 模型管理

查看可用模型：
```bash
ollama list
```

下载模型：
```bash
ollama pull llama3.1:latest
```

## 常见问题

### 1. WebSocket 连接失败

- 确保 Ollama 服务正在运行
- 检查防火墙设置，确保 11434 端口可访问
- 尝试刷新页面重新连接

### 2. 模型响应缓慢

- 检查本地硬件资源（CPU/GPU 使用率）
- 尝试使用更小的模型
- 确保 Ollama 服务正常运行

### 3. 聊天记录丢失

- 聊天记录保存在浏览器 localStorage 中
- 清除浏览器缓存会导致聊天记录丢失
- 可以手动导出聊天记录

## 开发说明

### 后端 API

- `GET /`：主页路由
- `POST /api/chat`：同步聊天 API
- `WebSocket /ws`：WebSocket 聊天端点
- `GET /api/models`：获取可用模型列表

### 前端功能

- 消息发送和接收
- 实时打字指示器
- 消息状态显示
- 聊天历史管理
- 模型切换

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！