import React from 'react';

function MessageList({ messages, messagesEndRef }) {
  return (
    <div className="message-list">
      {messages.length === 0 ? (
        <div className="welcome-message">
          <h3>Welcome to Hindsight Support!</h3>
          <p>Ask me about API errors, file uploads, rate limits, or any technical issues. I'll remember our conversation and get better with each interaction.</p>
          <div className="sample-questions">
            <p><strong>Try asking:</strong></p>
            <ul>
              <li>"I'm getting a 500 error when uploading files"</li>
              <li>"How do I increase my API rate limit?"</li>
              <li>"What was the solution to my file size issue?"</li>
            </ul>
          </div>
        </div>
      ) : (
        messages.map((msg) => (
          <MessageItem key={msg.id} message={msg} />
        ))
      )}
      <div ref={messagesEndRef} />
    </div>
  );
}

function MessageItem({ message }) {
  const isUser = message.type === 'user';

  return (
    <div className={`message-row ${isUser ? 'user' : 'bot'}`}>
      <div className="message-bubble">
        {message.text.split('\n').map((line, i) => (
          <React.Fragment key={i}>
            {line}
            {i < message.text.split('\n').length - 1 && <br />}
          </React.Fragment>
        ))}
      </div>
      <div className="message-time">
        {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
      </div>
    </div>
  );
}

export default MessageList;