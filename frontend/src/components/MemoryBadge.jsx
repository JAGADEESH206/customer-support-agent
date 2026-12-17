import React from 'react';

function MemoryBadge({ memoryUsed, previousInteractions, similarIssuesFound }) {
  if (previousInteractions === 0 && !memoryUsed) {
    return null;
  }

  return (
    <div className="memory-badge">
      <div className="badge-icon">🧠</div>
      <div className="badge-content">
        <span className="badge-title">Memory Status</span>
        <span className="badge-details">
          {previousInteractions > 0 && `${previousInteractions} history ${previousInteractions === 1 ? 'record' : 'records'}`}
          {similarIssuesFound && ' • Similar issues found'}
          {memoryUsed && ' • Memory activated'}
        </span>
      </div>
    </div>
  );
}

export default MemoryBadge;