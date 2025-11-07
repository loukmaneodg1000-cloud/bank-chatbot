class ChatInterface {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.escalationSection = document.getElementById('escalationSection');
        this.escalateBtn = document.getElementById('escalateBtn');
        this.backBtn = document.getElementById('backBtn');
        this.quickActions = document.getElementById('quickActions');
        
        this.initEventListeners();
        this.updateTime();
    }
    
    initEventListeners() {
        // Envoi de message
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Actions rapides
        document.querySelectorAll('.quick-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.messageInput.value = e.target.getAttribute('data-message');
                this.sendMessage();
            });
        });
        
        // Escalade
        this.escalateBtn.addEventListener('click', () => this.escalateToHuman());
        
        // Retour
        if (this.backBtn) {
            this.backBtn.addEventListener('click', () => {
                window.location.href = '/';
            });
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;
        
        // Ajout du message utilisateur
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            
            // Ajout de la réponse du bot
            this.addMessage(data.response, 'bot', data);
            
            // Gestion de l'escalade
            if (data.escalation) {
                this.showEscalationSection();
            } else {
                this.hideEscalationSection();
            }
            
        } catch (error) {
            console.error('Erreur:', error);
            this.addMessage('Désolé, une erreur est survenue. Veuillez réessayer.', 'bot');
        }
    }
    
    addMessage(content, sender, metadata = {}) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.innerHTML = `<strong>${sender === 'user' ? 'Vous' : 'Assistant'}:</strong> ${this.formatMessage(content)}`;
        
        const messageTime = document.createElement('div');
        messageTime.className = 'message-time';
        messageTime.textContent = this.getCurrentTime();
        
        // Ajout des métadonnées si disponibles
        if (metadata.intent && metadata.confidence) {
            const metadataDiv = document.createElement('div');
            metadataDiv.className = 'message-metadata';
            metadataDiv.style.fontSize = '0.8em';
            metadataDiv.style.color = '#666';
            metadataDiv.style.marginTop = '5px';
            metadataDiv.textContent = `Intention: ${metadata.intent} (${metadata.confidence})`;
            messageDiv.appendChild(metadataDiv);
        }
        
        messageDiv.appendChild(messageContent);
        messageDiv.appendChild(messageTime);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(content) {
        // Formatage des messages avec émojis et sauts de ligne
        return content
            .replace(/\n/g, '<br>')
            .replace(/🚨/g, '🚨 ')
            .replace(/💰/g, '💰 ')
            .replace(/💳/g, '💳 ');
    }
    
    async escalateToHuman() {
        const message = "Je souhaite parler à un conseiller humain";
        
        try {
            const response = await fetch('/api/escalate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            this.addMessage(data.response, 'bot');
            this.hideEscalationSection();
            
        } catch (error) {
            console.error('Erreur:', error);
            this.addMessage('Erreur lors de la demande d\'escalade', 'bot');
        }
    }
    
    showEscalationSection() {
        this.escalationSection.style.display = 'block';
    }
    
    hideEscalationSection() {
        this.escalationSection.style.display = 'none';
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('fr-FR', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
    }
    
    updateTime() {
        const timeElement = document.getElementById('currentTime');
        if (timeElement) {
            timeElement.textContent = this.getCurrentTime();
        }
    }
}

// Initialisation quand la page est chargée
document.addEventListener('DOMContentLoaded', () => {
    new ChatInterface();
});