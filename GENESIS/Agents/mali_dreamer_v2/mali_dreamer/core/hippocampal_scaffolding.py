"""
Mali Dreamer v2.0 - Hippocampal Scaffolding
Resonance-based memory retrieval - Mali remembers by FEELING, not just by TIME
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path


@dataclass
class MemoryTrace:
    """A single memory with emotional resonance"""
    timestamp: datetime
    content: str
    emotional_vector: np.ndarray  # The "feeling" of this memory
    salience: float              # How important/memorable this is
    memory_type: str             # "dream", "interaction", "experience"
    zone_context: str            # Where this memory occurred
    companions_present: List[str] # Who was there
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "content": self.content,
            "emotional_vector": self.emotional_vector.tolist(),
            "salience": self.salience,
            "memory_type": self.memory_type,
            "zone_context": self.zone_context,
            "companions_present": self.companions_present
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MemoryTrace':
        """Create from dictionary"""
        return cls(
            timestamp=datetime.fromisoformat(data["timestamp"]),
            content=data["content"],
            emotional_vector=np.array(data["emotional_vector"]),
            salience=data["salience"],
            memory_type=data["memory_type"],
            zone_context=data["zone_context"],
            companions_present=data["companions_present"]
        )


class HippocampalScaffolding:
    """
    Resonance-based memory system for Mali
    
    Instead of chronological retrieval, memories are accessed by emotional similarity.
    Just like human memory - we remember by feeling, not by timestamp.
    """
    
    def __init__(self, data_dir: Path, max_memories: int = 10000):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.max_memories = max_memories
        self.memories: List[MemoryTrace] = []
        self.emotional_clusters: Dict[str, List[int]] = {}  # emotion -> memory indices
        
        # Memory consolidation parameters
        self.consolidation_threshold = 0.85  # Similarity threshold for clustering
        self.salience_decay_rate = 0.995     # How memories fade over time
        self.dream_memory_weight = 0.7       # Dreams are less "real" than interactions
        
        # Load existing memories
        self._load_memories()
    
    def store_memory(self, content: str, emotional_vector: np.ndarray, 
                    memory_type: str, zone_context: str = "unknown",
                    companions_present: List[str] = None) -> None:
        """
        Store a new memory with emotional resonance
        
        Args:
            content: The memory content (dream, interaction, etc.)
            emotional_vector: The emotional "fingerprint" of this memory
            memory_type: Type of memory ("dream", "interaction", "experience")
            zone_context: Where this memory occurred
            companions_present: Who was present during this memory
        """
        companions_present = companions_present or []
        
        # Calculate salience based on memory type and emotional intensity
        emotional_intensity = np.linalg.norm(emotional_vector)
        base_salience = {
            "interaction": 0.8,
            "experience": 0.9,
            "dream": 0.6,
            "zone_transition": 0.7
        }.get(memory_type, 0.5)
        
        salience = min(1.0, base_salience + (emotional_intensity * 0.2))
        
        # Create memory trace
        memory = MemoryTrace(
            timestamp=datetime.now(),
            content=content,
            emotional_vector=emotional_vector,
            salience=salience,
            memory_type=memory_type,
            zone_context=zone_context,
            companions_present=companions_present
        )
        
        # Add to memory store
        self.memories.append(memory)
        
        # Maintain memory limit
        if len(self.memories) > self.max_memories:
            self._consolidate_memories()
        
        # Update emotional clusters
        self._update_clusters(len(self.memories) - 1)
        
        # Periodic save
        if len(self.memories) % 10 == 0:
            self._save_memories()
    
    def retrieve_memories_by_feeling(self, current_emotional_vector: np.ndarray,
                                   similarity_threshold: float = 0.85,
                                   max_memories: int = 5) -> List[MemoryTrace]:
        """
        Retrieve memories that FEEL similar to the current emotional state
        
        Args:
            current_emotional_vector: Current emotional state
            similarity_threshold: Minimum cosine similarity for retrieval
            max_memories: Maximum number of memories to return
            
        Returns:
            List of emotionally similar memories, sorted by relevance
        """
        if not self.memories:
            return []
        
        # Calculate similarities
        similarities = []
        for i, memory in enumerate(self.memories):
            # Cosine similarity between emotional vectors
            similarity = self._cosine_similarity(
                current_emotional_vector, 
                memory.emotional_vector
            )
            
            # Weight by salience and recency
            recency_weight = self._calculate_recency_weight(memory.timestamp)
            weighted_similarity = similarity * memory.salience * recency_weight
            
            if similarity >= similarity_threshold:
                similarities.append((i, weighted_similarity, memory))
        
        # Sort by weighted similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top memories
        return [mem for _, _, mem in similarities[:max_memories]]
    
    def retrieve_memories_by_context(self, zone_context: str, 
                                   companions: List[str] = None,
                                   max_memories: int = 3) -> List[MemoryTrace]:
        """
        Retrieve memories from a specific context (zone, companions)
        
        Args:
            zone_context: The zone to search for memories
            companions: Companions that should be present in memories
            max_memories: Maximum memories to return
            
        Returns:
            List of contextually relevant memories
        """
        companions = companions or []
        
        relevant_memories = []
        for memory in self.memories:
            # Check zone match
            zone_match = memory.zone_context == zone_context
            
            # Check companion overlap
            companion_overlap = len(set(memory.companions_present) & set(companions))
            
            if zone_match or companion_overlap > 0:
                # Calculate relevance score
                relevance = memory.salience
                if zone_match:
                    relevance += 0.3
                if companion_overlap > 0:
                    relevance += 0.2 * companion_overlap
                
                relevant_memories.append((relevance, memory))
        
        # Sort by relevance and return top memories
        relevant_memories.sort(key=lambda x: x[0], reverse=True)
        return [mem for _, mem in relevant_memories[:max_memories]]
    
    def get_memory_summary(self, timeframe_hours: int = 24) -> Dict:
        """
        Get a summary of recent memories for telemetry
        
        Args:
            timeframe_hours: Hours to look back for summary
            
        Returns:
            Dictionary with memory statistics
        """
        cutoff_time = datetime.now().timestamp() - (timeframe_hours * 3600)
        recent_memories = [
            m for m in self.memories 
            if m.timestamp.timestamp() > cutoff_time
        ]
        
        if not recent_memories:
            return {
                "total_memories": len(self.memories),
                "recent_memories": 0,
                "dominant_emotions": [],
                "memory_types": {},
                "average_salience": 0.0
            }
        
        # Analyze memory types
        memory_types = {}
        for memory in recent_memories:
            memory_types[memory.memory_type] = memory_types.get(memory.memory_type, 0) + 1
        
        # Find dominant emotions (cluster analysis)
        dominant_emotions = self._analyze_dominant_emotions(recent_memories)
        
        # Calculate average salience
        avg_salience = np.mean([m.salience for m in recent_memories])
        
        return {
            "total_memories": len(self.memories),
            "recent_memories": len(recent_memories),
            "dominant_emotions": dominant_emotions,
            "memory_types": memory_types,
            "average_salience": float(avg_salience),
            "oldest_memory": self.memories[0].timestamp.isoformat() if self.memories else None,
            "newest_memory": self.memories[-1].timestamp.isoformat() if self.memories else None
        }
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _calculate_recency_weight(self, timestamp: datetime) -> float:
        """Calculate recency weight for memory retrieval"""
        hours_ago = (datetime.now() - timestamp).total_seconds() / 3600
        
        # Exponential decay with half-life of 24 hours
        return np.exp(-hours_ago / 24.0)
    
    def _update_clusters(self, memory_index: int):
        """Update emotional clusters with new memory"""
        memory = self.memories[memory_index]
        
        # Find the most similar existing cluster
        best_cluster = None
        best_similarity = 0.0
        
        for cluster_name, indices in self.emotional_clusters.items():
            if indices:  # Check if cluster has memories
                # Calculate average emotional vector for this cluster
                cluster_vectors = [self.memories[i].emotional_vector for i in indices if i < len(self.memories)]
                if cluster_vectors:
                    avg_vector = np.mean(cluster_vectors, axis=0)
                    similarity = self._cosine_similarity(memory.emotional_vector, avg_vector)
                    
                    if similarity > best_similarity and similarity > self.consolidation_threshold:
                        best_similarity = similarity
                        best_cluster = cluster_name
        
        # Add to existing cluster or create new one
        if best_cluster:
            self.emotional_clusters[best_cluster].append(memory_index)
        else:
            # Create new cluster
            cluster_name = f"emotion_cluster_{len(self.emotional_clusters)}"
            self.emotional_clusters[cluster_name] = [memory_index]
    
    def _consolidate_memories(self):
        """Remove least salient memories when at capacity"""
        # Sort by salience (accounting for decay)
        current_time = datetime.now()
        
        for memory in self.memories:
            # Apply salience decay based on age
            hours_old = (current_time - memory.timestamp).total_seconds() / 3600
            decay_factor = self.salience_decay_rate ** hours_old
            memory.salience *= decay_factor
        
        # Sort by salience and keep the most important memories
        self.memories.sort(key=lambda m: m.salience, reverse=True)
        
        # Remove least salient memories
        memories_to_remove = len(self.memories) - int(self.max_memories * 0.8)
        if memories_to_remove > 0:
            self.memories = self.memories[:-memories_to_remove]
        
        # Rebuild clusters after consolidation
        self.emotional_clusters = {}
        for i in range(len(self.memories)):
            self._update_clusters(i)
    
    def _analyze_dominant_emotions(self, memories: List[MemoryTrace]) -> List[str]:
        """Analyze dominant emotional themes in a set of memories"""
        if not memories:
            return []
        
        # Simple clustering based on emotional vector similarity
        emotion_groups = []
        
        for memory in memories:
            # Find which group this memory belongs to
            assigned = False
            for group in emotion_groups:
                avg_vector = np.mean([m.emotional_vector for m in group], axis=0)
                similarity = self._cosine_similarity(memory.emotional_vector, avg_vector)
                
                if similarity > 0.7:  # Threshold for grouping
                    group.append(memory)
                    assigned = True
                    break
            
            if not assigned:
                emotion_groups.append([memory])
        
        # Sort groups by size and return labels
        emotion_groups.sort(key=len, reverse=True)
        
        # Generate descriptive labels for top groups
        labels = []
        for i, group in enumerate(emotion_groups[:3]):  # Top 3 emotions
            avg_intensity = np.mean([np.linalg.norm(m.emotional_vector) for m in group])
            group_size = len(group)
            
            if avg_intensity > 0.8:
                intensity_label = "intense"
            elif avg_intensity > 0.5:
                intensity_label = "moderate"
            else:
                intensity_label = "subtle"
            
            labels.append(f"{intensity_label}_emotion_{i+1} ({group_size} memories)")
        
        return labels
    
    def _save_memories(self):
        """Save memories to persistent storage"""
        save_path = self.data_dir / "hippocampal_memories.json"
        
        try:
            data = {
                "memories": [m.to_dict() for m in self.memories],
                "clusters": self.emotional_clusters,
                "metadata": {
                    "total_memories": len(self.memories),
                    "last_saved": datetime.now().isoformat(),
                    "consolidation_threshold": self.consolidation_threshold
                }
            }
            
            with open(save_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"Failed to save memories: {e}")
    
    def _load_memories(self):
        """Load memories from persistent storage"""
        save_path = self.data_dir / "hippocampal_memories.json"
        
        if not save_path.exists():
            return
        
        try:
            with open(save_path, 'r') as f:
                data = json.load(f)
            
            # Load memories
            self.memories = [MemoryTrace.from_dict(m) for m in data.get("memories", [])]
            
            # Load clusters
            self.emotional_clusters = data.get("clusters", {})
            
            print(f"Loaded {len(self.memories)} memories from hippocampal storage")
            
        except Exception as e:
            print(f"Failed to load memories: {e}")
            self.memories = []
            self.emotional_clusters = {}