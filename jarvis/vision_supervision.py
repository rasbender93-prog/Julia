"""Adaptador opcional para anotações de visão computacional com supervision."""
from __future__ import annotations


def supervision_status() -> dict:
    try:
        import supervision as sv
        return {"provider":"roboflow-supervision","installed":True,
                "version":getattr(sv,"__version__","unknown"),
                "capabilities":["detection_annotations","video_frame_utilities","zones_and_tracking"],
                "model_inference_included":False,
                "note":"Supervision padroniza e visualiza resultados; o detector/modelo deve ser selecionado separadamente."}
    except ImportError:
        return {"provider":"roboflow-supervision","installed":False,"version":None,
                "capabilities":[],"model_inference_included":False,
                "install_hint":"Instalação opcional em ambiente isolado: supervision (MIT)."}


def annotate_detections(image, detections):
    """Anota imagem usando Detections já produzidas por um modelo autorizado."""
    try:
        import supervision as sv
    except ImportError as exc:
        raise RuntimeError("A biblioteca supervision não está instalada.") from exc
    return sv.BoxAnnotator().annotate(scene=image.copy(), detections=detections)
