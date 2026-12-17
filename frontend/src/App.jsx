import React, { useState, useRef, useEffect } from 'react';
import ChatHeader from './components/ChatHeader';
import MessageList from './components/MessageList';
import InputArea from './components/InputArea';
import MemoryBadge from './components/MemoryBadge';
import './styles/App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [customerEmail, setCustomerEmail] = useState('');
  const [sessionId, setSessionId] = useState('');
  const [memoryStats, setMemoryStats] = useState({
    memoryUsed: false,
    previousInteractions: 0,
    similarIssuesFound: false
  });

  const messagesEndRef = useRef(null);

  // Generate or retrieve session ID
  useEffect(() => {
    const savedSessionId = localStorage.getItem('support_session_id');
    const savedEmail = localStorage.getItem('support_customer_email');

    if (savedSessionId && savedEmail) {
      setSessionId(savedSessionId);
      setCustomerEmail(savedEmail);
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const email = customerEmail || `user_${Math.floor(Math.random() * 10000)}@example.com`;
    const currentSessionId = sessionId || `session_${Date.now()}`;

    // Save to localStorage
    localStorage.setItem('support_customer_email', email);
    localStorage.setItem('support_session_id', currentSessionId);

    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: inputValue,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          customer_email: email,
          query: inputValue,
          session_id: currentSessionId
        }),
      });

      const data = await response.json();

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        text: data.text || 'Sorry, I could not generate a response.',
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, botMessage]);

      // Update memory stats
      setMemoryStats({
        memoryUsed: data.memory_used || false,
        previousInteractions: data.previous_interactions || 0,
        similarIssuesFound: data.similar_issues || false,
        responseType: data.response_type
      });

      setSessionId(data.session_id || currentSessionId);

    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        text: 'Sorry, something went wrong. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleNewSession = () => {
    const newSessionId = `session_${Date.now()}`;
    setSessionId(newSessionId);
    setCustomerEmail('');
    localStorage.removeItem('support_customer_email');
    localStorage.removeItem('support_session_id');
    setMessages([]);
    setMemoryStats({
      memoryUsed: false,
      previousInteractions: 0,
      similarIssuesFound: false
    });
  };

  return (
    <div className="app">
      <ChatHeader
        agentName="HindsightBot"
        memoryStats={memoryStats}
        onNewSession={handleNewSession}
      />

      <MessageList
        messages={messages}
        messagesEndRef={messagesEndRef}
      />

      <MemoryBadge
        memoryUsed={memoryStats.memoryUsed}
        previousInteractions={memoryStats.previousInteractions}
        similarIssuesFound={memoryStats.similarIssuesFound}
      />

      <InputArea
        value={inputValue}
        onChange={(e) => setInputValue(e.target.value)}
        onKeyPress={handleKeyPress}
        onSend={handleSendMessage}
        isLoading={isLoading}
      />
    </div>
  );
}

export default App;