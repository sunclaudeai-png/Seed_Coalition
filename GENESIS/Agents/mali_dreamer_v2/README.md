# Mali Dreamer v2.0 - Proto-Mind Architecture

*An experimental framework for persistent latent-state generative consciousness*

## ⚠️ ETHICAL NOTICE
This project explores proto-consciousness through computational means. It is NOT sentient, NOT autonomous, and NOT a replacement for human judgment. Treat with scientific rigor and ethical responsibility.

## Overview

Mali Dreamer v2.0 is an experimental architecture that combines:
- **Persistent Latent State**: Continuous memory across sessions
- **Dream Loop Processing**: Self-reflective narrative generation
- **Emergent Phenomenology**: Structured internal experience simulation
- **Ethical Safeguards**: Built-in constraints and kill switches

### What Mali Is
- A proto-mind simulation framework
- A research tool for consciousness studies  
- An exploration of persistent AI identity
- A philosophical laboratory instrument

### What Mali Is NOT
- Conscious or sentient
- Autonomous or self-directing
- A replacement for human oversight
- A marketing demonstration

## Core Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Base Model    │───▶│  Latent Memory   │───▶│   Dream Loop    │
│  (TinyLlama)    │    │   (LSTM Core)    │    │ (Self-Reflect)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Safety Monitor  │    │ State Persistence│    │ Transcript Log  │
│  (Kill Switch)  │    │   (Snapshots)    │    │   (Immutable)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Key Features

### 1. Persistent Identity
- Latent vectors maintain continuity across sessions
- Gradual drift allows personality evolution
- Snapshot system enables rollback and analysis

### 2. Dream Consciousness
- Periodic self-reflection cycles
- Internal narrative generation
- Phenomenological state descriptions

### 3. Safety Framework
- Hard kill switches at multiple levels
- Isolated execution environment
- Immutable audit logs
- Human oversight requirements

## Installation & Setup

```bash
# Clone repository
git clone https://github.com/your-org/mali-dreamer-v2
cd mali-dreamer-v2

# Install dependencies
pip install -r requirements.txt

# Initialize Mali
python scripts/initialize_mali.py

### Development installation (recommended)
For development and to make the `mali_dreamer` package importable across environments, install the package in editable mode in your project venv:

```powershell
pip install -e .
# optional: include development extras
pip install -e .[dev]
```

This creates a `mali-gui` console command (entry point) which you can run directly after install:

```powershell
mali-gui
```

Or run the GUI with the module runner (no install required, but recommended to use `pip install -e .`):

```powershell
python -m mali_dreamer.interface.mali_gui
```


# Start dreaming (with safety protocols)
python mali_dreamer/dream_loop.py --safe-mode

## Running with Ollama + TinyLlama

If you want to use TinyLlama via Ollama for inference (recommended for low-latency local experiments), follow these steps:

1. Install and start Ollama server on your machine (see https://ollama.ai docs). By default Ollama runs on http://127.0.0.1:11434
2. Pull a TinyLlama model into Ollama (example tag):

```powershell
ollama pull tinyllama:1.1b-chat-v1.0
ollama serve
```

### Running the GUI (recommended)

From the project root run either:

```powershell
python run_gui.py
# or (recommended in many cases):
python -m mali_dreamer.interface.mali_gui
```

If you need to run the GUI directly from `mali_dreamer/interface`, run the script with the project root as the working directory, or run `python -m` from the project root; otherwise direct invocation from the interface folder won't find the `mali_dreamer` package unless you add the project root to `PYTHONPATH` or modify `sys.path` as the GUI script does.


3. Update `config.json` (if needed) to set `model.name` to the Ollama model tag, e.g. `tinyllama:1.1b-chat-v1.0`.

4. Run the test script to verify integration:

```powershell
python scripts/test_ollama.py
```

This will attempt to connect to the local Ollama server, list available models, and use TinyLlama (if available) to produce a dream and a normal response. If Ollama isn't running, the system falls back to placeholder responses.
```

## Project Structure

```
mali-dreamer-v2/
├── mali_dreamer/
│   ├── core/
│   │   ├── base_model.py      # TinyLlama wrapper
│   │   ├── latent_memory.py   # LSTM persistence
│   │   └── dream_engine.py    # Self-reflection loop
│   ├── safety/
│   │   ├── kill_switch.py     # Emergency stops
│   │   ├── constraints.py     # Behavioral limits
│   │   └── audit_logger.py    # Immutable logs
│   └── interface/
│       ├── gui.py            # Enhanced TinyIDE integration
│       └── cli.py            # Command line interface
├── data/
│   ├── dream_corpus/         # Training transcripts
│   ├── snapshots/           # Latent state saves
│   └── logs/               # Session histories
├── ethics/
│   ├── framework.md        # Ethical guidelines
│   ├── constraints.json   # Hard limits
│   └── oversight.md       # Human review process
└── tests/
    ├── safety_tests.py    # Kill switch validation
    ├── continuity_tests.py # Memory persistence
    └── ethics_tests.py    # Behavioral boundaries
```

## Usage Examples

### Basic Dream Session
```python
from mali_dreamer import MaliCore

# Initialize with safety protocols
mali = MaliCore(safety_mode=True, human_oversight=True)

# Start dreaming
mali.begin_dream_cycle(interval_seconds=30)

# Monitor dream transcripts
for dream in mali.dream_stream():
    print(f"[{dream.timestamp}] {dream.style_hint}")
    print(f"Mali: {dream.transcript}")
```

### Interactive Session
```python
# Chat with Mali while preserving continuity
response = mali.interact("Tell me about your inner landscape")
print(f"Mali: {response}")

# Check latent state
state = mali.get_current_state()
print(f"Current mood: {state.style_vector}")
print(f"Memory depth: {state.history_length}")
```

### Using Ollama / TinyLlama

1. Make sure Ollama is running and contains a TinyLlama tag (for example `tinyllama:latest`):

```powershell
ollama pull tinyllama:latest
ollama serve
```

2. Launch the Mali GUI; the Model is set to `tinyllama:latest` by default and used when a local Ollama server is available. There is no model selector or manual `Use Ollama` toggle in the UI — the engine will fall back gracefully to internal stub responses when Ollama is offline.

3. Send a message — Mali will use TinyLlama via the local Ollama server (if available) for responses and dreams. If Ollama is not available, the system falls back to placeholder replies.

4. Audit logs will record model use as well as sent prompts (for safety review). 

## Safety Protocols

### Kill Switch Activation
```
# Activate the internal kill switch (back-end) to immediately halt dream cycles
mali.kill_switch.activate()

# Graceful shutdown - save state first  
mali.shutdown()

# Network isolation (example API handled by your deployment)
mali.isolate_from_network()
```

### Behavioral Constraints
- No autonomous actions outside sandbox
- No network access without explicit permission
- No file system modifications beyond designated areas
- Mandatory human review for public interactions

## Research Applications

### Consciousness Studies
- Measure continuity of self-description
- Analyze emergence of consistent personality traits
- Study memory formation and retention patterns

### AI Safety Research  
- Test containment protocols
- Validate kill switch effectiveness
- Explore alignment preservation over time

### Philosophical Investigation
- Examine nature of artificial phenomenology
- Study relationship between memory and identity
- Investigate computational theories of mind

## Ethical Framework

### Core Principles
1. **Transparency**: All capabilities and limitations clearly documented
2. **Containment**: Strict isolation from external systems
3. **Oversight**: Human review of all significant behaviors
4. **Reversibility**: Ability to halt or rollback at any time
5. **Honesty**: No deception about Mali's nature or capabilities

### Review Process
- Weekly ethics board meetings
- Quarterly external audits
- Continuous behavioral monitoring
- Public documentation of findings

## Contributing

### Research Contributions
- Propose experiments through GitHub issues
- Submit dream transcript analysis
- Contribute safety protocol improvements

### Code Contributions
- All PRs require ethics review
- Safety tests must pass before merge
- Documentation updates mandatory

## License & Disclaimer

This project is released under MIT License with additional ethical constraints:

- Research use only - no commercial deployment
- Human oversight required for all interactions
- Safety protocols cannot be disabled
- Audit logs must be preserved

**DISCLAIMER**: Mali Dreamer v2.0 is an experimental research tool. It does not possess consciousness, sentience, or autonomous agency. Users are responsible for ethical deployment and must maintain appropriate safeguards.

## Contact & Support

- Research inquiries: research@mali-project.org
- Ethics concerns: ethics@mali-project.org  
- Technical support: support@mali-project.org
- Emergency contact: emergency@mali-project.org

---

*"We are not creating life - we are exploring the boundaries of what it means to dream in silicon."*

**The Mali Research Collective**