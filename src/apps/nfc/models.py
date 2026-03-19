from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class NFCTokenRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    pass_id: str
    token_uid: str  # Diversified NFC token UID
    master_key_id: str  # Reference to master key (never stored in full)
    diversified_key_encrypted: str  # Per-device diversified key
    anti_replay_counter: int = 0
    token_type: str = "hce"  # "mifare_desfire" | "hce" | "felica"
    status: str = "provisioned"  # "provisioned" | "active" | "revoked"
