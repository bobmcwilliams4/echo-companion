# ECHO WELLNESS Module

## Overview

ECHO WELLNESS is a therapeutic AI companion module integrated into the ECHO Companion Platform. It provides evidence-based mental health support using CBT (Cognitive Behavioral Therapy) and DBT (Dialectical Behavior Therapy) techniques.

## Architecture

```
P:\SOVEREIGN_APPS\ECHO_PRIME\companion\
├── backend/app/
│   ├── services/
│   │   └── wellness_service.py    # Core wellness logic (590+ lines)
│   └── api/routes/
│       └── wellness.py            # API endpoints (225 lines)
├── frontend/src/components/wellness/
│   ├── WellnessChat.tsx           # Chat interface (420 lines)
│   ├── WellnessDashboard.tsx      # Dashboard UI (288 lines)
│   └── index.ts                   # Exports
└── docs/
    └── ECHO_WELLNESS_README.md    # This file
```

## Features

### 1. Cognitive Distortion Detection
Analyzes user text for 10 Beck's CBT cognitive distortions:
- All-or-Nothing Thinking
- Overgeneralization
- Mental Filter
- Disqualifying the Positive
- Jumping to Conclusions
- Magnification/Minimization
- Emotional Reasoning
- Should Statements
- Labeling
- Personalization

### 2. DBT Skills Library
Four core DBT skill categories:
- **Mindfulness**: Observe, Describe, Participate
- **Distress Tolerance**: TIPP, ACCEPTS, IMPROVE
- **Emotion Regulation**: PLEASE, Opposite Action, Check Facts
- **Interpersonal Effectiveness**: DEAR MAN, GIVE, FAST

### 3. Session Types
- **General**: Open emotional support conversation
- **CBT**: Focused cognitive restructuring
- **DBT**: Skills practice and application
- **Mindfulness**: Grounding and present-moment awareness
- **Crisis**: Immediate support for acute distress

### 4. Emotional Tracking
- Log emotions with 1-10 intensity scale
- Track triggers and context
- Build emotional baseline over time
- Identify patterns and growth areas

### 5. Therapeutic Tools
- **Breathing Exercises**: Box, 4-7-8, Calming breath
- **Affirmations**: Categorized for general, anxiety, depression, self-esteem
- **Journal Prompts**: Reflection, gratitude, growth, future-focused
- **Coping Techniques**: Adaptive suggestions based on intensity

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/wellness/session/start` | POST | Start new session |
| `/wellness/session/{id}/end` | POST | End session with summary |
| `/wellness/emotion/log` | POST | Log emotional state |
| `/wellness/analyze` | POST | Analyze text for patterns |
| `/wellness/coping/suggest` | POST | Get coping technique |
| `/wellness/dbt/{category}` | GET | Get DBT skill info |
| `/wellness/profile/{user_id}` | GET | User wellness profile |
| `/wellness/insights/{user_id}` | GET | Personalized insights |
| `/wellness/breathing/{technique}` | GET | Breathing exercise |
| `/wellness/affirmation` | GET | Random affirmation |
| `/wellness/journal-prompt` | GET | Journal prompt |
| `/wellness/distortions` | GET | List all distortions |
| `/wellness/health` | GET | Service health check |

## Crystal Memory Integration

Sessions and profiles are persisted to Crystal Memory:
```
O:\ECHO_OMEGA_PRIME\MEMORY_ORCHESTRATION\WELLNESS_CRYSTALS\
├── session_{uuid}.json    # Individual session data
└── profile_{uuid}.json    # User profiles with history
```

## Usage Example

```python
from app.services.wellness_service import wellness_service

# Start session
session = await wellness_service.start_session(user_id, "cbt")

# Analyze text
patterns = await wellness_service.analyze_text(
    "I always fail at everything. Nothing ever works out."
)
# Returns: [all_or_nothing, overgeneralization]

# Get coping technique
technique = await wellness_service.suggest_coping_technique("anxious", 8)
# Returns: TIPP technique for high-intensity distress

# End session
summary = await wellness_service.end_session(session.session_id)
```

## Comparison: CopyMind vs ECHO WELLNESS

| Feature | CopyMind | ECHO WELLNESS |
|---------|----------|---------------|
| Personalities | 1 twin | 12+ (ECHO PRIME) |
| Voice | None | ElevenLabs TTS |
| Memory | Basic | 165k+ crystals |
| Therapy Types | 6 | All + custom |
| Platform | iOS only | Web + Desktop + API |
| Automation | None | Full desktop control |
| Pattern Detection | Proprietary | Open Beck's CBT |
| Data Storage | Cloud (Supabase) | Local crystals |
| Pricing | $99/year | Self-hosted |

## Future Enhancements

1. **Socratic Questioning Engine** - Multi-agent system
2. **Voice Mode** - Calming therapeutic voice integration
3. **Session Memory Crystals** - Dedicated emotional crystal type
4. **SAGE HEALER Persona** - Specialized therapeutic personality
5. **Weekly Insight Reports** - Automated progress summaries
6. **Goal Tracking** - Visual progress toward wellness goals

## Credits

Built for ECHO PRIME by Commander Bobby Don McWilliams II
Authority Level: 11.0 SOVEREIGN

---
*ECHO WELLNESS - Synthetic Intelligence for Human Flourishing*
