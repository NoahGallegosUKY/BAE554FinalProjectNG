# Local Hermes configuration

`hermes-config.yaml` is the secret-free configuration for the dedicated `water-quality` Hermes profile. `Modelfile` creates `bae554-water:4b` from the already-installed `qwen3.5:4b`, with 64,000 context tokens and a default temperature of 0.7. It reuses the original model weights.

The local base model reports 4.2B parameters and Q4_K_M quantization. Ollama serves the model at `http://127.0.0.1:11434/v1`. The profile enables the custom `water_quality` toolset and disables persistent memory. The launcher explicitly selects that toolset and preloads the project skill. The checking tool reads numbers and returns JSON; it has no shell, network, file-writing, or device-control capability.

Run `setup_hermes.ps1` to refresh the installed skill, plugin, and profile configuration after edits. This script backs up an existing profile config before replacing it. Restart the project session after changing the skill. Plugin changes may also require a gateway restart; do not restart other active work without checking first.

Provider setup reference: https://hermes-agent.nousresearch.com/docs/integrations/providers
