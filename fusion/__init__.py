"""
Fusion Package Initialization
"""

from fusion.context_fusion import (
    ContextFusion,
    FusedContext,
    ModalityInput,
    Modality,
    get_fusion_engine,
    fuse_context
)

__all__ = [
    "ContextFusion",
    "FusedContext",
    "ModalityInput",
    "Modality",
    "get_fusion_engine",
    "fuse_context"
]
