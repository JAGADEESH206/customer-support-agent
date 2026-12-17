import React from 'react';

function ChatHeader({ agentName, memoryStats, onNewSession }) {
  return (
    <div className="chat-header">
      <div className="header-content">
        <h2 className="agent-name">{agentName}</h2>
        <p className="subtitle">Memory-Augmented Support Agent</p>
      </div>

      <div className="header-stats">
        {memoryStats.previousInteractions > 0 && (
          <span className="interaction-count">
            🧠 {memoryStats.previousInteractions} past interactions
          </span>
        )}
        <button onClick={onNewSession} className="new-session-btn">
          New Chat
        </button>
      </div>
    </div>
  );
}

export default ChatHeader;