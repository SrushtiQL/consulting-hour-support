"""Conversation Tracking Middleware for Agent Framework"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from primary_agent.agent import add_to_conversation_history


class ConversationTracker:
    """Track and persist conversation history"""
    
    def __init__(self, storage_file: str = "conversations.json"):
        self.storage_file = storage_file
        self.conversations: Dict[str, List[Dict]] = {}
        self._load_conversations()
    
    def _load_conversations(self):
        """Load conversations from storage"""
        if Path(self.storage_file).exists():
            try:
                with open(self.storage_file, 'r') as f:
                    self.conversations = json.load(f)
            except:
                self.conversations = {}
    
    def _save_conversations(self):
        """Save conversations to storage"""
        with open(self.storage_file, 'w') as f:
            json.dump(self.conversations, f, indent=2)
    
    def track_message(self, conversation_id: str, role: str, content: str):
        """Track a message in the conversation"""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        self.conversations[conversation_id].append(message)
        
        # Also add to the global conversation history for escalations
        add_to_conversation_history(role, content)
        
        self._save_conversations()
    
    def get_conversation(self, conversation_id: str) -> List[Dict]:
        """Get all messages for a conversation"""
        return self.conversations.get(conversation_id, [])
    
    def get_recent_messages(self, conversation_id: str, count: int = 10) -> List[Dict]:
        """Get recent messages from a conversation"""
        messages = self.conversations.get(conversation_id, [])
        return messages[-count:] if messages else []
    
    def clear_conversation(self, conversation_id: str):
        """Clear a conversation"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            self._save_conversations()


# Global tracker instance
tracker = ConversationTracker()
