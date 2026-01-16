import os
import json
import httpx
from datetime import datetime
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Header, Footer, Input, Static
from textual.binding import Binding


class ChatMessage(Static):
    """A chat message widget."""
    
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        super().__init__()
        
    def render(self) -> str:
        role_label = "You" if self.role == "user" else "Assistant"
        role_class = "user-message" if self.role == "user" else "assistant-message"
        
        return f"[bold]{role_label}:[/bold]\n{self.content}"


class ChatAgent(App):
    """A terminal chat agent using OpenRouter API."""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #chat-container {
        height: 1fr;
        overflow-y: auto;
        border: solid $primary;
        margin: 1;
        padding: 1;
    }
    
    #input-container {
        height: auto;
        dock: bottom;
        padding: 1;
        background: $panel;
    }
    
    #user-input {
        width: 1fr;
    }
    
    ChatMessage {
        margin: 1 0;
        padding: 1;
        border: solid $primary-lighten-1;
    }
    
    .user-message {
        background: $primary-darken-2;
    }
    
    .assistant-message {
        background: $success-darken-2;
    }
    
    #status {
        height: 1;
        background: $panel;
        color: $text-muted;
        padding: 0 1;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit", show=True),
        Binding("ctrl+l", "clear", "Clear Chat", show=True),
    ]
    
    def __init__(self):
        super().__init__()
        self.api_key = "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"
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.messages = []
        self.memory_file = "apt_memory.json"
        self.max_tokens = 3000
        self.load_memory()
        
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Container(id="chat-container")
        yield Static("Ready to chat!", id="status")
        with Horizontal(id="input-container"):
            yield Input(placeholder="Type your message here...", id="user-input")
        yield Footer()
    
    def on_mount(self) -> None:
        """Focus the input when app starts and restore previous messages."""
        self.query_one("#user-input", Input).focus()
        
        # Display loaded messages
        if self.messages:
            for msg in self.messages:
                self.display_message(msg['role'], msg['content'])
            self.query_one("#status", Static).update("Previous conversation loaded")
    
    def load_memory(self) -> None:
        """Load conversation memory from file."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.messages = data.get('messages', [])
            except Exception:
                self.messages = []
    
    def save_memory(self) -> None:
        """Save conversation memory to file."""
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'messages': self.messages
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.query_one("#status", Static).update(f"Failed to save: {str(e)}")
    
    def estimate_tokens(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 characters)."""
        return len(text) // 4
    
    def trim_messages_to_token_limit(self) -> None:
        """Trim old messages to stay under token limit."""
        total_tokens = sum(self.estimate_tokens(msg['content']) for msg in self.messages)
        
        # Keep removing oldest messages (but keep system context if any)
        while total_tokens > self.max_tokens and len(self.messages) > 2:
            # Remove the oldest user-assistant pair
            removed = self.messages.pop(0)
            total_tokens -= self.estimate_tokens(removed['content'])
        
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle user input submission."""
        user_message = event.value.strip()
        if not user_message:
            return
            
        # Clear input
        event.input.value = ""
        
        # Add user message to chat
        self.messages.append({"role": "user", "content": user_message})
        self.display_message("user", user_message)
        
        # Trim to token limit before sending
        self.trim_messages_to_token_limit()
        
        # Update status
        self.query_one("#status", Static).update("🤔 Thinking...")
        
        # Get AI response
        await self.get_ai_response()
        
    def display_message(self, role: str, content: str) -> None:
        """Display a message in the chat."""
        chat_container = self.query_one("#chat-container", Container)
        message_widget = ChatMessage(role, content)
        
        # Apply styling based on role
        if role == "user":
            message_widget.add_class("user-message")
        else:
            message_widget.add_class("assistant-message")
            
        chat_container.mount(message_widget)
        message_widget.scroll_visible()
        
    async def get_ai_response(self) -> None:
        """Get response from OpenRouter API."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "openai/gpt-3.5-turbo",
                        "messages": self.messages,
                        "max_tokens": 1000,
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assistant_message = data["choices"][0]["message"]["content"]
                    
                    # Add to conversation history
                    self.messages.append({"role": "assistant", "content": assistant_message})
                    
                    # Display assistant message
                    self.display_message("assistant", assistant_message)
                    
                    # Save memory
                    self.save_memory()
                    
                    self.query_one("#status", Static).update("✓ Ready")
                else:
                    error_msg = f"Error: {response.status_code} - {response.text}"
                    self.display_message("assistant", error_msg)
                    self.query_one("#status", Static).update("❌ Error")
                    
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.display_message("assistant", error_msg)
            self.query_one("#status", Static).update("❌ Error")
    
    def action_clear(self) -> None:
        """Clear the chat history."""
        self.messages = []
        chat_container = self.query_one("#chat-container", Container)
        chat_container.remove_children()
        self.save_memory()
        self.query_one("#status", Static).update("Chat cleared. Ready!")


if __name__ == "__main__":
    app = ChatAgent()
    app.run()
