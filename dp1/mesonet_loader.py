import os

from mesonet_arch import build_meso4, build_mesoinception4


def load_mesonet(model_name: str = "MesoInception_DF.h5"):
    """
    Load pretrained MesoNet weights (author-provided).

    The loaded model outputs a sigmoid in [0,1] where:
    - 0.0 => real
    - 1.0 => fake
    """
    weights_path = os.path.join("models", "mesonet", model_name)
    if not os.path.exists(weights_path):
        return None

    model = build_mesoinception4() if model_name.lower().startswith("mesoinception") else build_meso4()
    model.load_weights(weights_path)
    return model

