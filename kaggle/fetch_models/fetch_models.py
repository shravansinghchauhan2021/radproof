"""Runs once on Kaggle: saves the two gated models as private notebook output, so later notebooks need no Hugging Face key."""
from huggingface_hub import snapshot_download
from kaggle_secrets import UserSecretsClient

token = UserSecretsClient().get_secret("HF_TOKEN")
for repo in ("google/medgemma-1.5-4b-it", "google/medsiglip-448"):
    path = snapshot_download(repo, token=token, local_dir=f"/kaggle/working/{repo.split('/')[1]}",
                             allow_patterns=["*.json", "*.safetensors", "*.model", "*.jinja", "*.txt"])
    print("saved", path)
