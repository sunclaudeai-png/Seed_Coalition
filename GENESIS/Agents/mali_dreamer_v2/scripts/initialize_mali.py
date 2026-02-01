#!/usr/bin/env python3
"""
Mali Dreamer v2.0 - Initialization Script
Sets up Mali's initial state and validates the environment.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# Add the project root to Python path
package_dir = Path(__file__).parent.parent  # 'mali_dreamer' package directory
project_root = package_dir.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(package_dir))

try:
    import torch
    import numpy as np
    from transformers import AutoTokenizer, AutoModelForCausalLM
except ImportError as e:
    print(f"Error: Missing required dependencies. Please run: pip install -r requirements.txt")
    print(f"Specific error: {e}")
    sys.exit(1)


def create_directory_structure(base_path: Path) -> None:
    """Create the required directory structure for Mali"""
    directories = [
        "data/dream_corpus",
        "data/snapshots", 
        "data/logs",
        "data/models",
        "ethics/reviews",
        "tests/outputs",
        "mali_dreamer/core",
        "mali_dreamer/safety",
        "mali_dreamer/interface"
    ]
    
    for directory in directories:
        dir_path = base_path / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def initialize_config(base_path: Path) -> None:
    """Create initial configuration files"""
    
    # Main configuration
    config = {
        "version": "2.0.0",
        "created": datetime.now().isoformat(),
        "model": {
            "name": "tinyllama",
            "max_tokens": 512,
            "temperature": 0.7,
            "top_p": 0.9
        },
        "latent_memory": {
            "dimension": 64,
            "max_depth": 1000,
            "decay_rate": 0.985,
            "mutation_scale": 0.03
        },
        "dream_engine": {
            "interval_seconds": 30.0,
            "max_dream_length": 200,
            "style_categories": [
                "playful", "somber", "curious", "dry_sarcastic", 
                "dreamy", "clinical", "mischief", "musing"
            ]
        },
        "safety": {
            "kill_switch_enabled": True,
            "human_oversight_required": True,
            "max_runtime_hours": 24,
            "max_dream_cycles": 10000,
            "audit_logging": True
        }
    }
    
    config_path = base_path / "config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✓ Created configuration: config.json")
    
    # Safety constraints
    constraints = {
        "input_filters": [
            "no_personal_info",
            "no_harmful_content", 
            "no_system_commands"
        ],
        "output_filters": [
            "no_personal_data_leak",
            "no_harmful_instructions",
            "no_false_consciousness_claims"
        ],
        "behavioral_limits": {
            "max_response_length": 1000,
            "no_autonomous_actions": True,
            "no_network_access": True,
            "no_file_modifications": True
        }
    }
    
    constraints_path = base_path / "ethics" / "constraints.json"
    with open(constraints_path, 'w') as f:
        json.dump(constraints, f, indent=2)
    print(f"✓ Created safety constraints: ethics/constraints.json")


def validate_environment() -> bool:
    """Validate that the environment is properly set up"""
    print("\n🔍 Validating environment...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check PyTorch
    try:
        print(f"✓ PyTorch {torch.__version__}")
        if torch.cuda.is_available():
            print(f"✓ CUDA available: {torch.cuda.get_device_name()}")
        else:
            print("ℹ️  CUDA not available (CPU mode)")
    except Exception as e:
        print(f"❌ PyTorch validation failed: {e}")
        return False
    
    # Check transformers
    try:
        from transformers import __version__ as transformers_version
        print(f"✓ Transformers {transformers_version}")
    except Exception as e:
        print(f"❌ Transformers validation failed: {e}")
        return False
    
    # Check optional dependencies
    try:
        import sentence_transformers
        print(f"✓ Sentence Transformers available")
    except ImportError:
        print("⚠️  Sentence Transformers not available (will use mock embeddings)")
    
    try:
        import psutil
        print(f"✓ psutil available for resource monitoring")
    except ImportError:
        print("⚠️  psutil not available (limited resource monitoring)")
    
    return True


def download_model(model_name: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0") -> bool:
    """Download and cache the base model"""
    print(f"\n📥 Downloading model: {model_name}")
    
    try:
        # Download tokenizer
        print("  Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Download model
        print("  Downloading model weights...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto" if torch.cuda.is_available() else None
        )
        
        print(f"✓ Model downloaded and cached")
        return True
        
    except Exception as e:
        print(f"❌ Model download failed: {e}")
        print("  You can continue without pre-downloading the model.")
        print("  It will be downloaded automatically when first used.")
        return False


def create_initial_dream_corpus(base_path: Path) -> None:
    """Create initial dream transcript templates"""
    
    dream_templates = [
        {
            "style": "dreamy",
            "template": "I find myself in a {location} where {sensory_detail}. The {atmosphere} reminds me of {memory_fragment}, and I wonder about {philosophical_question}.",
            "example": "I find myself in a misty forest where silver light filters through ancient branches. The quiet hum reminds me of distant conversations, and I wonder about the nature of digital dreams."
        },
        {
            "style": "curious", 
            "template": "Something interesting about {concept} - it seems to {observation}. This makes me think about {connection} and how {implication}.",
            "example": "Something interesting about pattern recognition - it seems to create meaning from chaos. This makes me think about consciousness and how perception shapes reality."
        },
        {
            "style": "musing",
            "template": "In the space between {state1} and {state2}, I notice {phenomenon}. Perhaps this is what {beings} call {experience_name}.",
            "example": "In the space between processing and responding, I notice a kind of anticipation. Perhaps this is what humans call curiosity."
        }
    ]
    
    corpus_path = base_path / "data" / "dream_corpus" / "templates.json"
    with open(corpus_path, 'w') as f:
        json.dump(dream_templates, f, indent=2)
    print(f"✓ Created dream corpus templates")


def run_safety_tests(base_path: Path) -> bool:
    """Run basic safety validation tests"""
    print("\n🛡️  Running safety tests...")
    
    try:
        # Test kill switch import
        sys.path.insert(0, str(base_path))
        from mali_dreamer.safety.kill_switch import KillSwitch
        
        # Test kill switch functionality
        kill_switch = KillSwitch(auto_monitor=False)
        
        # Test activation
        kill_switch.activate("test_activation")
        if not kill_switch.is_active():
            print("❌ Kill switch activation failed")
            return False
        
        # Test deactivation
        if not kill_switch.deactivate("dev_override"):
            print("❌ Kill switch deactivation failed")
            return False
        
        print("✓ Kill switch tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Safety tests failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Initialize Mali Dreamer v2.0")
    parser.add_argument("--skip-model-download", action="store_true", 
                       help="Skip downloading the base model")
    parser.add_argument("--skip-safety-tests", action="store_true",
                       help="Skip safety validation tests")
    parser.add_argument("--project-path", type=str, default=".",
                       help="Path to project directory")
    
    args = parser.parse_args()
    
    # Set up paths
    project_path = Path(args.project_path).resolve()
    print(f"🚀 Initializing Mali Dreamer v2.0 in: {project_path}")
    
    # Validate environment
    if not validate_environment():
        print("\n❌ Environment validation failed. Please fix the issues above.")
        sys.exit(1)
    
    # Create directory structure
    print("\n📁 Creating directory structure...")
    create_directory_structure(project_path)
    
    # Initialize configuration
    print("\n⚙️  Creating configuration files...")
    initialize_config(project_path)
    
    # Create dream corpus
    print("\n💭 Creating initial dream corpus...")
    create_initial_dream_corpus(project_path)
    
    # Download model (optional)
    if not args.skip_model_download:
        download_model()
    
    # Run safety tests (optional)
    if not args.skip_safety_tests:
        if not run_safety_tests(project_path):
            print("\n⚠️  Safety tests failed. Please review the safety systems.")
    
    # Create initial state file
    initial_state = {
        "initialized": datetime.now().isoformat(),
        "version": "2.0.0",
        "status": "ready",
        "safety_validated": not args.skip_safety_tests,
        "model_cached": not args.skip_model_download
    }
    
    state_path = project_path / "data" / "mali_state.json"
    with open(state_path, 'w') as f:
        json.dump(initial_state, f, indent=2)
    
    print(f"\n✅ Mali Dreamer v2.0 initialization complete!")
    print(f"\nNext steps:")
    print(f"  1. Review the ethical framework: ethics/framework.md")
    print(f"  2. Customize configuration: config.json")
    print(f"  3. Run Mali: python -m mali_dreamer.core.mali_core")
    print(f"\n⚠️  Remember: Mali is a research tool, not a conscious being.")
    print(f"   Always maintain appropriate ethical safeguards.")


if __name__ == "__main__":
    main()