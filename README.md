# Ollama 聊天机器人网页应用

基于 Python FastAPI 和 Ollama 的可视化聊天机器人网页应用。

## 功能特性

### 核心功能
- 🤖 **实时聊天**: 基于 WebSocket 的实时双向通信
- 📝 **消息流式响应**: 支持流式输出，避免长时间等待
- 💾 **聊天历史**: 本地存储聊天记录
- 📱 **响应式设计**: 适配桌面、平板和移动设备
- ⌨️ **快捷键支持**: Enter 键发送消息，Shift+Enter 换行

### 用户体验
- ⏳ **输入状态指示**: 显示“正在输入”动画
- 🕒 **时间戳**: 每条消息显示发送/接收时间
- 🎨 **现代化界面**: 使用 Tailwind CSS 构建美观的界面
- 🚨 **错误提示**: 友好的错误处理和提示信息

## 技术架构

### 后端
- **FastAPI**: 高性能 Python Web 框架
- **WebSocket**: 实时双向通信
- **HTTPX**: 异步 HTTP 客户端，用于调用 Ollama API
- **Jinja2**: 模板引擎，用于渲染 HTML 页面

### 前端
- **HTML5**: 页面结构
- **Tailwind CSS**: 现代化 CSS 框架
- **JavaScript (ES6+)**: 前端交互逻辑
- **Font Awesome**: 图标库

## 安装和运行

### 前提条件
- Python 3.10+
- Ollama 已安装并运行
- Llama 3.1 模型已下载

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd ollama-web-135
   ```

2. **安装依赖**
   ```bash
   pip install .
   ```

3. **启动 Ollama 服务**
   ```bash
   ollama serve
   ```

4. **下载 Llama 3.1 模型**
   ```bash
   ollama pull llama3.1:latest
   ```

5. **运行应用**
   ```bash
   python main.py
   ```

6. **访问应用**
   打开浏览器访问: http://localhost:8001

## 使用说明

### 基本使用
1. 在输入框中输入消息
2. 点击“发送”按钮或按 Enter 键发送消息
3. 等待 Ollama 回复
4. 查看聊天历史记录

### 快捷键
- `Enter`: 发送消息
- `Shift+Enter`: 换行

### 聊天历史
- 聊天记录自动保存到浏览器的 localStorage
- 刷新页面后聊天记录会自动加载

## 项目结构

```
ollama-web-135/
├── main.py                 # 主应用入口
├── pyproject.toml          # 项目配置和依赖
├── README.md              # 项目文档
├── templates/             # HTML 模板
│   └── index.html         # 主页面模板
└── static/                # 静态文件
    ├── js/                # JavaScript 文件
    │   └── app.js         # 前端应用逻辑
    └── css/               # CSS 样式文件
```

## API 接口

### WebSocket 接口
- **地址**: `/ws`
- **功能**: 实时聊天通信
- **消息格式**: JSON

### HTTP 接口
- **地址**: `/`
- **方法**: GET
- **功能**: 返回主页面

## 配置说明

### 环境变量
- `OLLAMA_API_URL`: Ollama API 地址 (默认: http://localhost:11434/api/chat)
- `DEFAULT_MODEL`: 默认模型 (默认: llama3.1:latest)

### 端口配置
应用默认运行在 8000 端口，可以通过修改 `main.py` 中的端口号来更改。

## 常见问题

### 问题: 连接 Ollama API 失败
**解决方法**:
1. 确保 Ollama 服务正在运行
2. 确保 Llama 3.1 模型已下载
3. 检查 API 地址配置是否正确

### 问题: 聊天历史丢失
**解决方法**:
- 聊天历史存储在浏览器的 localStorage 中
- 清除浏览器缓存会导致聊天历史丢失

### 问题: 界面显示异常
**解决方法**:
- 确保网络连接正常，Tailwind CSS 和 Font Awesome 可以正常加载
- 尝试刷新页面

## 开发指南

### 开发环境设置
1. 安装 Python 3.10+
2. 安装依赖: `pip install .`
3. 运行开发服务器: `python main.py`

### 代码结构
- `main.py`: 后端逻辑，包括 WebSocket 处理和 API 调用
- `templates/index.html`: 前端页面模板
- `static/js/app.js`: 前端交互逻辑

### 扩展功能
- 支持多模型选择
- 添加语音输入
- 支持消息导出
- 添加主题切换

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或联系开发者。