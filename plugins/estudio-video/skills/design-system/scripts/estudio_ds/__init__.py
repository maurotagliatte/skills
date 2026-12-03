"""Design system de vídeo (HyperFrames), genérico: a marca vem do projeto (.estudio-video/projeto.json). Importe com:

    import sys; sys.path.insert(0, "<plugin>/skills/design-system/scripts")
    from estudio_ds import Pagina, edl, legenda, enquadramento, componentes, chat, cta, marcas, sons, mix, midia, tokens, classificacao, elementos

Só stdlib + ffmpeg no caminho principal (roda em `python3 -I`, Python 3.9+). Pillow/OpenCV só nas funções que
dizem isso, importados sob demanda.
"""
from . import projeto, tokens, edl, legenda, enquadramento, componentes, chat, cta, marcas, sons, mix, midia, efeitos, classificacao, elementos  # noqa: F401
from .pagina import Pagina  # noqa: F401

__version__ = "2.0.0"
