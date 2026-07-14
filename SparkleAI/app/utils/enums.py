import enum


class TenantStatus(str, enum.Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class ProductCategory(str, enum.Enum):
    NECKLACE = "necklace"
    EARRING = "earring"
    RING = "ring"
    BRACELET = "bracelet"
    BANGLE = "bangle"


class ProductStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class AssetStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SessionStatus(str, enum.Enum):
    ACTIVE = "active"
    ENDED = "ended"
    ABANDONED = "abandoned"


class EventType(str, enum.Enum):
    TRYON_STARTED = "tryon_started"
    TRYON_ENDED = "tryon_ended"
    PRODUCT_VIEWED = "product_viewed"
    ASSET_LOADED = "asset_loaded"
    ADD_TO_CART = "add_to_cart"
    PURCHASE_ATTRIBUTED = "purchase_attributed"
    DWELL_TIME = "dwell_time"


class ActorType(str, enum.Enum):
    USER = "user"
    API_KEY = "api_key"
    SYSTEM = "system"
