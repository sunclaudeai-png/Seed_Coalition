import numpy as np
from mali_dreamer.core.dream_engine import DreamEngine


class FakeOllama:
    def __init__(self):
        self.available = True
        self.model = 'fake-model:1.0'
        self.last_kwargs = None

    def chat(self, prompt: str, timeout: float = 30.0, **kwargs):
        # Save kwargs provided by DreamEngine forward; record them on the fake
        self.last_kwargs = kwargs or {}
        return f"FAKE_RESPONSE for prompt: {prompt[:30]}"


def test_dream_engine_uses_ollama_client():
    client = FakeOllama()
    de = DreamEngine(llm_client=client)
    lat = np.zeros(128, dtype=np.float32)
    resp = de.generate_response("Hello world", current_latent=lat)
    assert isinstance(resp, str)
    assert resp.startswith("FAKE_RESPONSE")


def test_dream_engine_generate_dream_uses_ollama():
    client = FakeOllama()
    de = DreamEngine(llm_client=client, model_config={'temperature': 0.5})
    lat = np.zeros(128, dtype=np.float32)
    dream = de.generate_dream(current_latent=lat, seed_prompt="test seed")
    assert isinstance(dream, str)
    assert dream.startswith("FAKE_RESPONSE")
    # Ensure the model_config was forwarded to the client
    assert client.last_kwargs is not None and client.last_kwargs.get('temperature', None) == 0.5


def test_dream_engine_response_uses_config():
    client = FakeOllama()
    de = DreamEngine(llm_client=client, model_config={'temperature': 0.6, 'max_tokens': 120})
    lat = np.zeros(128, dtype=np.float32)
    resp = de.generate_response("Hello again", current_latent=lat)
    assert resp.startswith("FAKE_RESPONSE")
    assert client.last_kwargs is not None and client.last_kwargs.get('temperature', None) == 0.6
    assert client.last_kwargs.get('max_tokens', None) == 120
    # Ensure `messages` array was forwarded (structured prompt)
    assert 'messages' in client.last_kwargs and isinstance(client.last_kwargs['messages'], list)
