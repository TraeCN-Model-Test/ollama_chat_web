// 聊天应用主逻辑
class ChatApp {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.currentAssistantMessage = null;
        this.chatHistory = [];
        this.model = 'llama3.1:latest';
        
        this.init();
    }

    init() {
        this.loadChatHistory();
        this.setupWebSocket();
        this.setupEventListeners();
    }

    // 加载聊天历史
    loadChatHistory() {
        const savedHistory = localStorage.getItem('chatHistory');
        if (savedHistory) {
            try {
                this.chatHistory = JSON.parse(savedHistory);
                this.renderChatHistory();
            } catch (e) {
                console.error('加载聊天历史失败:', e);
                this.chatHistory = [];
            }
        }
    }

    // 保存聊天历史
    saveChatHistory() {
        localStorage.setItem('chatHistory', JSON.stringify(this.chatHistory));
    }

    // 渲染聊天历史
    renderChatHistory() {
        const chatMessages = document.getElementById('chat-messages');
        chatMessages.innerHTML = '';
        
        this.chatHistory.forEach(message => {
            this.renderMessage(message);
        });
        
        this.scrollToBottom();
    }

    // 渲染单个消息
    renderMessage(message) {
        const chatMessages = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        
        if (message.role === 'user') {
            messageDiv.className = 'flex justify-end mb-4';
            messageDiv.innerHTML = `
                <div class="max-w-[80%] bg-blue-500 text-white rounded-lg px-4 py-3 shadow-sm">
                    <div class="text-sm font-semibold mb-1 flex items-center gap-2">
                        <i class="fas fa-user"></i>
                        你
                    </div>
                    <div class="text-base">${this.escapeHtml(message.content)}</div>
                    <div class="text-xs text-blue-200 mt-1 text-right">
                        ${this.formatTimestamp(message.timestamp)}
                    </div>
                </div>
            `;
        } else if (message.role === 'assistant') {
            messageDiv.className = 'flex justify-start mb-4';
            messageDiv.innerHTML = `
                <div class="max-w-[80%] bg-gray-200 text-gray-800 rounded-lg px-4 py-3 shadow-sm">
                    <div class="text-sm font-semibold mb-1 flex items-center gap-2">
                        <i class="fas fa-robot"></i>
                        Ollama
                    </div>
                    <div class="text-base">${this.escapeHtml(message.content)}</div>
                    <div class="text-xs text-gray-500 mt-1">
                        ${this.formatTimestamp(message.timestamp)}
                    </div>
                </div>
            `;
        }
        
        chatMessages.appendChild(messageDiv);
    }

    // 转义HTML字符
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // 格式化时间戳
    formatTimestamp(timestamp) {
        const date = new Date(timestamp * 1000);
        return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    }

    // 设置WebSocket连接
    setupWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;
        
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('WebSocket连接已建立');
            this.isConnected = true;
            document.getElementById('status').textContent = '已连接';
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleMessage(data);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket错误:', error);
            document.getElementById('status').textContent = '连接错误';
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket连接已关闭');
            this.isConnected = false;
            document.getElementById('status').textContent = '已断开';
            // 尝试重新连接
            setTimeout(() => this.setupWebSocket(), 5000);
        };
    }

    // 处理消息
    handleMessage(data) {
        switch (data.type) {
            case 'user':
                // 用户消息
                const userMessage = {
                    role: 'user',
                    content: data.content,
                    timestamp: data.timestamp
                };
                this.chatHistory.push(userMessage);
                this.renderMessage(userMessage);
                this.saveChatHistory();
                break;
            
            case 'assistant_start':
                // 助手开始响应
                document.getElementById('typing-indicator').classList.remove('hidden');
                this.currentAssistantMessage = {
                    role: 'assistant',
                    content: '',
                    timestamp: data.timestamp
                };
                break;
            
            case 'assistant_chunk':
                // 助手响应片段
                if (this.currentAssistantMessage) {
                    this.currentAssistantMessage.content += data.content;
                    this.updateCurrentAssistantMessage();
                }
                break;
            
            case 'assistant_end':
                // 助手响应结束
                document.getElementById('typing-indicator').classList.add('hidden');
                if (this.currentAssistantMessage) {
                    this.currentAssistantMessage.content = data.content;
                    this.chatHistory.push(this.currentAssistantMessage);
                    this.renderMessage(this.currentAssistantMessage);
                    this.saveChatHistory();
                    this.currentAssistantMessage = null;
                }
                break;
            
            case 'error':
                // 错误消息
                this.showError(data.content);
                break;
        }
    }

    // 更新当前助手消息
    updateCurrentAssistantMessage() {
        const chatMessages = document.getElementById('chat-messages');
        const lastMessageDiv = chatMessages.lastElementChild;
        
        if (lastMessageDiv && lastMessageDiv.querySelector('.fa-robot')) {
            const contentDiv = lastMessageDiv.querySelector('.text-base');
            if (contentDiv) {
                contentDiv.innerHTML = this.escapeHtml(this.currentAssistantMessage.content);
            }
        } else {
            // 如果没有助手消息，则创建一个
            this.renderMessage(this.currentAssistantMessage);
        }
        
        this.scrollToBottom();
    }

    // 显示错误
    showError(message) {
        const chatMessages = document.getElementById('chat-messages');
        const errorDiv = document.createElement('div');
        errorDiv.className = 'bg-red-50 border-l-4 border-red-500 text-red-700 p-3 mb-4 rounded';
        errorDiv.innerHTML = `
            <div class="flex items-center gap-2">
                <i class="fas fa-exclamation-circle"></i>
                <strong>错误:</strong>
            </div>
            <div class="mt-2">${this.escapeHtml(message)}</div>
        `;
        chatMessages.appendChild(errorDiv);
        this.scrollToBottom();
    }

    // 滚动到底部
    scrollToBottom() {
        const messageContainer = document.querySelector('.message-container');
        messageContainer.scrollTop = messageContainer.scrollHeight;
    }

    // 设置事件监听器
    setupEventListeners() {
        const sendButton = document.getElementById('send-button');
        const messageInput = document.getElementById('message-input');
        
        // 发送按钮点击事件
        sendButton.addEventListener('click', () => this.sendMessage());
        
        // 输入框Enter键发送
        messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }

    // 发送消息
    sendMessage() {
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();
        
        if (!message) {
            return;
        }
        
        if (!this.isConnected) {
            this.showError('WebSocket连接未建立，请稍后重试');
            return;
        }
        
        // 发送消息到后端
        this.ws.send(JSON.stringify({
            message: message,
            model: this.model
        }));
        
        // 清空输入框
        messageInput.value = '';
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});