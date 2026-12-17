# Memory-Augmented Customer Support Agent

A demo project showing how Hindsight memory transforms generic chatbots into intelligent agents that learn and improve from every customer interaction.

## Project Structure

```
├── backend/                 # Python/Flask backend
│   ├── app.py              # Main API server
│   ├── memory_service.py   # Hindsight memory integration
│   ├── agent_logic.py      # Core agent decision logic
│   ├── requirements.txt    # Python dependencies
│   └── data/
│       └── support_tickets.json  # Sample support data
├── frontend/                # React frontend
│   ├── src/
│   │   ├── App.jsx         # Main Chat component
│   │   ├── components/
│   │   │   ├── ChatHeader.jsx
│   │   │   ├── MessageList.jsx
│   │   │   ├── InputArea.jsx
│   │   │   └── MemoryBadge.jsx
│   │   └── styles/
│   │       └── App.css
│   ├── index.html
│   └── package.json
└── docs/
    └── demo_scenario.md    # Before/after demo script
```

## How Memory Transforms Support

**Without Memory:** Agent treats each ticket like the first time, repeating same suggestions.

**With Hindsight:** 
- Remembers past customer issues
- Recalls successful resolutions
- Learns product quirks over time
- Gets faster with more interactions

## Quick Start

```bash
# Terminal 1: Start backend
cd backend && python app.py

# Terminal 2: Start frontend  
cd frontend && npm install && npm start
```

Visit http://localhost:3000

## Demo Flow

1. First interaction: Agent asks questions, provides generic help
2. Second interaction: Agent recalls previous ticket, faster resolution
3. Third interaction: Agent remembers preferred communication style

See `docs/demo_scenario.md` for the full demo script.