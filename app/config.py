"""Application configuration for KuralConnect.

Works out-of-the-box with zero environment variables or external API keys.
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("KURALCONNECT_DATA_DIR", str(BASE_DIR / "data")))
DB_PATH = Path(os.getenv("KURALCONNECT_DB_PATH", str(DATA_DIR / "kuralconnect.db")))
STATIC_DIR = BASE_DIR / "static"

APP_NAME = "KuralConnect"
APP_TAGLINE = "Turning Every Vendor's Voice into Local Customers."
APP_VERSION = "2.0.0"

DEFAULT_VENDOR_NAME = os.getenv("KURALCONNECT_DEFAULT_VENDOR", "Amma Suvai Homemade")
DEFAULT_DELIVERY_INFO = os.getenv(
    "KURALCONNECT_DEFAULT_DELIVERY",
    "Pickup at counter & local delivery within 3 km",
)
