import os

# Projenin kök dizini
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Mevcut Dosya Yolları (Eski verilerini korumak için kök dizine bakıyoruz)
IMAGES_DIR = os.path.join(BASE_DIR, "images")
METADATA_DIR = os.path.join(BASE_DIR, "metadata")
CHOICES_FILE = os.path.join(BASE_DIR, "choices.json")
USERS_FILE = os.path.join(BASE_DIR, "users.json")

# Klasörleri Otomatik Oluştur (Eğer silinmişse)
for path in [IMAGES_DIR, METADATA_DIR]:
    if not os.path.exists(path):
        os.makedirs(path)

# Motor Parametreleri (Default)
ENGINE_DEFAULTS = {
    "step": 0.35,
    "angle_amp": 0.5235, # pi/6
    "n_sides": 6,
    "N": 60000,
    "grid": 700,
    "R": 10
}

TIER_RULES = {
    "Legendary": {
        "min_rate": 0.90,
        "price": 1.50,
        "royalty": 10.0,
        "copies": 1,
        "sale_type": "Auction (Açık Artırma)",
        "color": "#FFD700"  # Gold
    },
    "Epic": {
        "min_rate": 0.75,
        "price": 0.75,
        "royalty": 7.5,
        "copies": 5,
        "sale_type": "Fixed + Offer",
        "color": "#A020F0"  # Purple
    },
    "Rare": {
        "min_rate": 0.50,
        "price": 0.25,
        "royalty": 5.0,
        "copies": 20,
        "sale_type": "Fixed Price",
        "color": "#1E90FF"  # Blue
    },
    "Common": {
        "min_rate": 0.25,
        "price": 0.05,
        "royalty": 2.5,
        "copies": 100,
        "sale_type": "Fixed Price",
        "color": "#32CD32"  # Green
    },
    "Draft": {
        "min_rate": 0.00,
        "price": 0.00,
        "royalty": 0.0,
        "copies": 0,
        "sale_type": "Burn (Elenmiş)",
        "color": "#808080"  # Grey
    }
}