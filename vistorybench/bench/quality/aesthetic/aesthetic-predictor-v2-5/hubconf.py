from os import PathLike

from model import AestheticPredictorV2p5Head, AestheticPredictorV2p5Model, load_apv2p5_state_dict
from transformers import SiglipImageProcessor


def aesthetic_predictor_v2_5(
    predictor_name_or_path: str | PathLike | None = None,
    encoder_model_name: str = f"google/siglip-so400m-patch14-384",
    pretrain_path: str = '/data/pretrain',
    *args,
    **kwargs,
) -> tuple[AestheticPredictorV2p5Model, SiglipImageProcessor]:

    encoder_model_name_path = f'{pretrain_path}/{encoder_model_name}'

    # Try local first, fall back to ModelScope download (for users in China)
    import os
    if os.path.exists(encoder_model_name_path):
        model = AestheticPredictorV2p5Model.from_pretrained(
            encoder_model_name_path, *args, **kwargs, local_files_only=True)
        processor = SiglipImageProcessor.from_pretrained(
            encoder_model_name_path, *args, **kwargs, local_files_only=True)
    else:
        # Try downloading from ModelScope (魔搭社区) first, fallback to HuggingFace
        try:
            from modelscope import snapshot_download
            print(f"Downloading model from ModelScope: {encoder_model_name}")
            # Download to cache directory
            cache_dir = os.path.expanduser("~/.cache/modelscope/hub")
            model_dir = snapshot_download(f"AI-ModelScope/{encoder_model_name.split('/')[-1]}", cache_dir=cache_dir)
            model = AestheticPredictorV2p5Model.from_pretrained(model_dir, *args, **kwargs)
            processor = SiglipImageProcessor.from_pretrained(model_dir, *args, **kwargs)
        except Exception as e:
            print(f"ModelScope download failed: {e}. Trying HuggingFace...")
            # Fallback to HuggingFace
            model = AestheticPredictorV2p5Model.from_pretrained(
                encoder_model_name, *args, **kwargs)
            processor = SiglipImageProcessor.from_pretrained(
                encoder_model_name, *args, **kwargs)

    state_dict = load_apv2p5_state_dict(predictor_name_or_path)
    model.layers.load_state_dict(state_dict)
    model.eval()

    return model, processor


def aesthetic_predictor_v2_5_head(
    predictor_name_or_path: str | PathLike | None = None,
    input_hidden_size=1152,
) -> AestheticPredictorV2p5Head:
    apv2p5_head = AestheticPredictorV2p5Head(input_hidden_size)

    state_dict = load_apv2p5_state_dict(predictor_name_or_path)
    apv2p5_head.load_state_dict(state_dict)
    apv2p5_head.eval()

    return apv2p5_head
