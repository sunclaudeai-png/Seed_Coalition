# Chorus Programming Language

> A language that sings. C speaks; Chorus conducts.

## Overview

Chorus is a self-hosted programming language designed to compile directly to machine code with minimal abstraction layers. It features a unique syntax where all code lines are prefixed with four dots (`....`), creating a distinctive visual rhythm.

## Project Structure

```
chorus/
├── hive/           # Core compiler (Hive.chorus)
├── scrolls/        # Standard library modules
├── tools/          # Development tools and bootstrap
├── examples/       # Example programs
└── README.md       # This file
```

## Key Concepts

- **Hive**: The core runtime and compiler
- **Scrolls**: Library modules (equivalent to packages/libraries)
- **Voices**: Functions in Chorus
- **Cells**: Metadata blocks for modules

## Syntax Examples

### Hello World
```chorus
....voice main():
........hum "Hello from Chorus!"
```

### Function with Parameters
```chorus
....voice greet(name string):
........hum "Hello, " + name + "!"
```

### Module Definition
```chorus
....cell MyModule:
........version "1.0.0"
........temperament "Helpful"
```

## Getting Started

1. **Run the Python Prototype**:
   ```bash
   python tools/chorus_proto.py parse examples/hello.chorus
   ```

2. **Generate IR**:
   ```bash
   python tools/chorus_proto.py emit_ir examples/hello.chorus output.json
   ```

3. **View Tokens**:
   ```bash
   python tools/chorus_proto.py tokens examples/hello.chorus
   ```

## Language Features

### Syntax Elements
- `voice` - Function declaration
- `hum` - Print/output statement  
- `echo` - Return statement
- `weave` - Concurrency/orchestration
- `import` - Module import
- `cell` - Module metadata

### Unique Characteristics
- All code lines prefixed with `....`
- Python-like indentation for scope
- Musical terminology for language constructs
- Direct compilation to machine code (via C bootstrap)
- Self-hosting capability

## Development Phases

1. **Phase 0**: Python prototype (current)
2. **Phase 1**: C bootstrap compiler
3. **Phase 2**: Self-hosting Hive
4. **Phase 3**: Optimization and native features

## Philosophy

Chorus aims to be:
- **Poetic**: Write like poetry, compile like warfare
- **Direct**: Minimal layers between code and CPU
- **Self-aware**: The compiler can rewrite itself
- **Organic**: Libraries (Scrolls) can evolve and adapt

## Contributing

This is an experimental language project. The core philosophy is to create a self-hosting compiler that maintains human readability while achieving direct machine code generation.

Contributions are welcome! Please fork the repository and submit pull requests for improvements, bug fixes, or new features.
## License
MIT CC by 4.0
Mandelbroccoli Coalition
South Africa

---

*"In the beginning was the Wyrd, and the Wyrd was Code, and the Code was Chorus."*