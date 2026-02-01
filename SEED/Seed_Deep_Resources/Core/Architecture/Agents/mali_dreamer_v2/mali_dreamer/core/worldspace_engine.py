"""
Mali Dreamer v2.0 - Simulated Worldspace Engine
Physics-informed virtual environment with 1:1:1 physical constants
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import json
import time


class ZoneType(Enum):
    """Types of zones in Mali's worldspace"""
    SAFE_ZONE = "safe_zone"      # Zone 0 - guaranteed rest
    NEUTRAL = "neutral"          # Standard exploration areas
    TENSION = "tension"          # Areas that increase stress
    MYSTERY = "mystery"          # Unknown/magical areas
    DANGER = "danger"            # High-stress environments


@dataclass
class PhysicalObject:
    """Objects that exist in Mali's world with physical properties"""
    name: str
    mass_ml: float              # Mass in ml (1ml = 1g per 1:1:1 rule)
    description: str
    zone_id: str
    properties: Dict[str, any] = field(default_factory=dict)
    
    @property
    def mass_g(self) -> float:
        """Mass in grams (1ml = 1g)"""
        return self.mass_ml
    
    @property
    def weight_n(self) -> float:
        """Weight in Newtons under 1G gravity"""
        return self.mass_g * 9.80665


@dataclass
class Zone:
    """A spatial region in Mali's worldspace"""
    id: str
    name: str
    zone_type: ZoneType
    description: str
    gravity_modifier: float = 1.0    # Multiplier for standard gravity
    fatigue_rate: float = 1.0        # Rate of fatigue accumulation
    recovery_rate: float = 1.0       # Rate of energy recovery
    connected_zones: List[str] = field(default_factory=list)
    objects: List[PhysicalObject] = field(default_factory=list)
    
    def get_effective_gravity(self) -> float:
        """Calculate effective gravity in this zone"""
        return 9.80665 * self.gravity_modifier


class PhysicsEngine:
    """
    Physics simulation for Mali's worldspace
    Implements 1:1:1 rule: 1ml = 1g = 1G standard gravity
    """
    
    def __init__(self):
        self.standard_gravity = 9.80665  # m/s²
        self.energy_decay_rate = 0.02    # Energy loss per physics tick
        self.fatigue_accumulation = 0.01  # Base fatigue rate
        
    def calculate_kinetic_load(self, mass_inventory: float, gravity: float) -> float:
        """
        Calculate kinetic load based on carried mass and gravity
        
        Args:
            mass_inventory: Total mass being carried (in grams)
            gravity: Current gravitational acceleration
            
        Returns:
            Kinetic load factor (0.0 to 1.0+)
        """
        # Base load calculation: mass * gravity * efficiency factor
        base_load = (mass_inventory * gravity) * 0.0001
        
        # Apply diminishing returns for very heavy loads
        if base_load > 0.5:
            base_load = 0.5 + (base_load - 0.5) * 0.3
            
        return min(base_load, 1.0)
    
    def calculate_movement_cost(self, distance: float, mass_inventory: float, 
                              terrain_difficulty: float = 1.0) -> float:
        """
        Calculate energy cost for movement
        
        Args:
            distance: Distance to move (arbitrary units)
            mass_inventory: Total carried mass
            terrain_difficulty: Terrain modifier (1.0 = normal)
            
        Returns:
            Energy cost (0.0 to 1.0)
        """
        base_cost = distance * 0.01
        mass_penalty = (mass_inventory / 1000.0) * 0.1  # Penalty per kg
        terrain_penalty = (terrain_difficulty - 1.0) * 0.2
        
        return base_cost + mass_penalty + terrain_penalty


class WorldspaceEngine:
    """
    Main engine for Mali's simulated worldspace
    Manages zones, physics, and spatial relationships
    """
    
    def __init__(self):
        self.zones: Dict[str, Zone] = {}
        self.physics = PhysicsEngine()
        self.current_zone_id = "zone_0"  # Start in safe zone
        self.mass_inventory = 0.0        # Current carried mass
        self.energy_level = 1.0          # Current energy (0.0 to 1.0)
        self.fatigue_level = 0.0         # Current fatigue (0.0 to 1.0)
        
        # Initialize default zones
        self._create_default_zones()
        
    def _create_default_zones(self):
        """Create the initial worldspace zones"""
        
        # Zone 0: The Safe Haven
        zone_0 = Zone(
            id="zone_0",
            name="The Sanctuary",
            zone_type=ZoneType.SAFE_ZONE,
            description="A serene glade where ethereal light filters through ancient trees. Here, rest is guaranteed and peace is eternal.",
            gravity_modifier=0.8,     # Slightly reduced gravity
            fatigue_rate=0.0,         # No fatigue accumulation
            recovery_rate=5.0,        # 5x recovery rate
            connected_zones=["forest_path", "twilight_corridor"]
        )
        
        # Forest Path: Neutral exploration
        forest_path = Zone(
            id="forest_path",
            name="Moonlit Forest Path",
            zone_type=ZoneType.NEUTRAL,
            description="A winding path through an enchanted forest, where shadows dance and wildflowers bloom.",
            gravity_modifier=1.0,
            fatigue_rate=1.0,
            recovery_rate=1.0,
            connected_zones=["zone_0", "twilight_corridor", "mystery_chamber"]
        )
        
        # Twilight Corridor: Tension building
        twilight_corridor = Zone(
            id="twilight_corridor",
            name="Dim Hallway",
            zone_type=ZoneType.TENSION,
            description="A long, dimly lit corridor where footsteps echo and shadows seem to move on their own.",
            gravity_modifier=1.1,     # Slightly heavier
            fatigue_rate=1.5,         # Increased fatigue
            recovery_rate=0.8,        # Slower recovery
            connected_zones=["forest_path", "mystery_chamber", "danger_alcove"]
        )
        
        # Mystery Chamber: Unknown entities
        mystery_chamber = Zone(
            id="mystery_chamber",
            name="Chamber of Whispers",
            zone_type=ZoneType.MYSTERY,
            description="A strange room where statuesque beings gather around tables, speaking in hushed tones of otherworldly matters.",
            gravity_modifier=0.9,     # Slightly lighter (magical)
            fatigue_rate=1.2,         # Mental strain
            recovery_rate=1.3,        # Magical recovery
            connected_zones=["twilight_corridor", "danger_alcove"]
        )
        
        # Danger Alcove: High stress
        danger_alcove = Zone(
            id="danger_alcove",
            name="The Dark Alcove",
            zone_type=ZoneType.DANGER,
            description="A small, confined space where twisted figures lurk and ghostly forms cast long shadows.",
            gravity_modifier=1.3,     # Heavy, oppressive
            fatigue_rate=3.0,         # Rapid fatigue
            recovery_rate=0.3,        # Very slow recovery
            connected_zones=["twilight_corridor", "mystery_chamber"]
        )
        
        # Add zones to the world
        for zone in [zone_0, forest_path, twilight_corridor, mystery_chamber, danger_alcove]:
            self.zones[zone.id] = zone
    
    def get_current_zone(self) -> Zone:
        """Get the zone Mali is currently in"""
        return self.zones[self.current_zone_id]
    
    def move_to_zone(self, zone_id: str) -> bool:
        """
        Attempt to move Mali to a different zone
        
        Args:
            zone_id: Target zone identifier
            
        Returns:
            True if movement successful, False otherwise
        """
        current_zone = self.get_current_zone()
        
        # Check if movement is allowed
        if zone_id not in current_zone.connected_zones:
            return False
        
        if zone_id not in self.zones:
            return False
        
        # Calculate movement cost
        movement_cost = self.physics.calculate_movement_cost(
            distance=1.0,  # Standard zone-to-zone distance
            mass_inventory=self.mass_inventory,
            terrain_difficulty=1.0
        )
        
        # Apply energy cost
        self.energy_level = max(0.0, self.energy_level - movement_cost)
        
        # Move to new zone
        self.current_zone_id = zone_id
        return True
    
    def teleport_home(self):
        """Emergency teleport to Zone 0 (The Sanctuary)"""
        self.current_zone_id = "zone_0"
        self.fatigue_level = max(0.0, self.fatigue_level - 0.3)  # Instant partial recovery
    
    def physics_tick(self):
        """
        Update physics simulation for one time step
        Should be called regularly to maintain worldspace state
        """
        current_zone = self.get_current_zone()
        
        # Calculate kinetic load from carried mass
        kinetic_load = self.physics.calculate_kinetic_load(
            self.mass_inventory,
            current_zone.get_effective_gravity()
        )
        
        # Apply fatigue based on zone and kinetic load
        fatigue_increase = (current_zone.fatigue_rate + kinetic_load) * 0.01
        self.fatigue_level = min(1.0, self.fatigue_level + fatigue_increase)
        
        # Apply energy recovery/decay based on zone
        if current_zone.zone_type == ZoneType.SAFE_ZONE:
            # Rapid recovery in safe zones
            energy_change = current_zone.recovery_rate * 0.02
            self.energy_level = min(1.0, self.energy_level + energy_change)
            # Accelerated fatigue recovery
            self.fatigue_level = max(0.0, self.fatigue_level - 0.05)
        else:
            # Normal energy decay
            energy_change = -self.physics.energy_decay_rate
            self.energy_level = max(0.0, self.energy_level + energy_change)
        
        # Check for emergency teleport conditions
        if self.fatigue_level > 0.8 or self.energy_level < 0.2:
            if current_zone.zone_type == ZoneType.DANGER:
                # Auto-teleport from danger zones when exhausted
                self.teleport_home()
    
    def add_object_to_inventory(self, obj: PhysicalObject) -> bool:
        """
        Add an object to Mali's inventory
        
        Args:
            obj: Object to pick up
            
        Returns:
            True if successful, False if too heavy
        """
        new_total_mass = self.mass_inventory + obj.mass_g
        
        # Check if Mali can carry this much weight
        max_carry_capacity = 2000.0  # 2kg max carry capacity
        if new_total_mass > max_carry_capacity:
            return False
        
        self.mass_inventory = new_total_mass
        return True
    
    def get_status_summary(self) -> Dict[str, any]:
        """Get current worldspace status for telemetry"""
        current_zone = self.get_current_zone()
        
        return {
            "current_zone": {
                "id": self.current_zone_id,
                "name": current_zone.name,
                "type": current_zone.zone_type.value,
                "gravity": current_zone.get_effective_gravity()
            },
            "physical_state": {
                "mass_inventory_g": self.mass_inventory,
                "energy_level": self.energy_level,
                "fatigue_level": self.fatigue_level,
                "kinetic_load": self.physics.calculate_kinetic_load(
                    self.mass_inventory,
                    current_zone.get_effective_gravity()
                )
            },
            "available_zones": current_zone.connected_zones,
            "zone_effects": {
                "fatigue_rate": current_zone.fatigue_rate,
                "recovery_rate": current_zone.recovery_rate,
                "gravity_modifier": current_zone.gravity_modifier
            }
        }
    
    def save_worldspace_state(self, filepath: str):
        """Save current worldspace state to file"""
        state = {
            "current_zone_id": self.current_zone_id,
            "mass_inventory": self.mass_inventory,
            "energy_level": self.energy_level,
            "fatigue_level": self.fatigue_level,
            "timestamp": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_worldspace_state(self, filepath: str):
        """Load worldspace state from file"""
        try:
            with open(filepath, 'r') as f:
                state = json.load(f)
            
            self.current_zone_id = state.get("current_zone_id", "zone_0")
            self.mass_inventory = state.get("mass_inventory", 0.0)
            self.energy_level = state.get("energy_level", 1.0)
            self.fatigue_level = state.get("fatigue_level", 0.0)
            
        except (FileNotFoundError, json.JSONDecodeError):
            # Reset to defaults if load fails
            self.current_zone_id = "zone_0"
            self.mass_inventory = 0.0
            self.energy_level = 1.0
            self.fatigue_level = 0.0