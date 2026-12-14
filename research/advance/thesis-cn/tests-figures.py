"""从存档清单重建 tests-two.pdf、tests-triples.pdf。需要微软雅黑和 ReportLab。"""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    spec = spec_from_file_location("testplots",here.parent/"paper"/"tests-figures.py")
    plots = module_from_spec(spec)
    spec.loader.exec_module(plots)
    plots.draw(here,True)
