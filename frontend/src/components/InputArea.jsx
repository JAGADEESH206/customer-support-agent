import React from 'react';

function InputArea({ value, onChange, onKeyPress, onSend, isLoading }) {
  return (
    <div className="input-area">
      <div className="input-container">
        <textarea
          value={value}
          onChange={onChange}
          onKeyPress={onKeyPress}
          placeholder="Ask me about your issue..."
          className="message-input"
          rows={2}
          disabled={isLoading}
        />
        <button
          onClick={onSend}
          disabled={!value.trim() || isLoading}
          className="send-button"
          title="Send"
        >
          {isLoading ? '⏳' : '→'}
        </button>
      </div>
      <div className="input-hint">
        Press Enter to send, Shift+Enter for new line
      </div>
    </div>
  );
}

export default InputArea;