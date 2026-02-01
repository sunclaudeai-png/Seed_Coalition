# Quantum Mod

A quantum mechanics simulation mod for Mandeltest2.

## Overview

This mod implements quantum mechanical effects in the game world:
- Quantum states and superposition
- Entanglement between particles
- Wave function collapse on observation
- Quantum tunneling through barriers
- Quantum teleportation mechanics

## Usage

### Basic Quantum States
```lua
-- Create a quantum state
local state = quantum.create_state()

-- Put particle in superposition
quantum.superpose(state)

-- Measure state (causes collapse)
local result = quantum.measure(state)
```

### Entanglement
```lua
-- Create entangled pair
local state1, state2 = quantum.create_entangled_pair()

-- Measure one affects the other
local result1 = quantum.measure(state1)
local result2 = quantum.measure(state2) -- Correlated with result1
```

### Quantum Tunneling
```lua
-- Check if tunneling is possible
local can_tunnel = quantum.check_tunneling(pos1, pos2, thickness)

-- Attempt tunneling
local success = quantum.tunnel_entity(entity, target_pos)
```

## API Reference

### State Management
- quantum.create_state()
- quantum.destroy_state(state)
- quantum.superpose(state)
- quantum.measure(state)

### Entanglement
- quantum.create_entangled_pair()
- quantum.entangle(state1, state2)
- quantum.check_entanglement(state1, state2)

### Tunneling
- quantum.check_tunneling(pos1, pos2, thickness)
- quantum.tunnel_entity(entity, target_pos)
- quantum.get_tunneling_probability(thickness)

### Wave Functions
- quantum.get_wave_function(state)
- quantum.set_wave_function(state, func)
- quantum.collapse_wave_function(state)

## Examples

See the `examples/` directory for practical usage examples.