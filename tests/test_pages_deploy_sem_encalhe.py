"""Regressão deploy Pages encalhado (AUD-09, 21/12/2026).

O run de Pages do commit de correção de CLS falhou no passo
deploy-pages com erro transitório de metadados do artefato
("No artifacts named github-pages were found"), apesar do upload
bem-sucedido. O commit seguinte não tocava docs/**, o filtro de
caminho do gatilho não redisparou o deploy e a Pages seguiu
servindo o index antigo (4.566 bytes, selo "indexando...") com o
HEAD já corrigido (9.138 bytes, pré-renderizado).

Trava: o gatilho de push na main não pode ter filtro de caminho,
para qualquer commit seguinte republicar docs/ e desencalhar um
deploy falho; workflow_dispatch continua como rota manual.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_pages_push_sem_filtro_de_caminho():
    yml = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    gatilho = yml.split("permissions:", 1)[0]
    assert "branches: [main]" in gatilho
    assert "paths:" not in gatilho
    assert "workflow_dispatch:" in gatilho


def test_pages_publica_pasta_docs():
    yml = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "path: docs" in yml
    assert "actions/deploy-pages@" in yml
