#!/usr/local/bin/python
"""Render Vibe's non-secret provider/model config from Portainer environment."""
import json
import os
from pathlib import Path

base = os.environ["VLLM_BASE_URL"].rstrip("/")
model = os.environ["VLLM_MODEL"]
if not base.endswith("/v1"):
    raise SystemExit("VLLM_BASE_URL doit se terminer par /v1")
if not model.strip() or model == "REPLACE_WITH_EXACT_MODEL_ID":
    raise SystemExit("VLLM_MODEL doit être l'identifiant exact du modèle")
config = f"""active_model = "mistral-small-local"
strict_config = true
enable_model_catalog = false
enable_builtin_models = false

[[providers]]
name = "vllm"
api_base = {json.dumps(base)}
api_key_env_var = "VLLM_API_KEY"
api_style = "openai"
backend = "generic"

[[models]]
name = {json.dumps(model)}
provider = "vllm"
alias = "mistral-small-local"
max_context_length = 16384
"""
home = Path(os.environ.get("VIBE_HOME", "/data/vibe"))
home.mkdir(parents=True, exist_ok=True)
target = home / "config.toml"
tmp = target.with_suffix(".toml.tmp")
tmp.write_text(config, encoding="utf-8")
tmp.replace(target)
