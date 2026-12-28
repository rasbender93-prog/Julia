"""Política para navegação acadêmica assistida; não executa Browser Use.

A busca bibliográfica deve preferir APIs. Browser-use só é indicado para páginas
públicas que exigem renderização/interação, sem login, submissões ou downloads.
"""
ALLOWED_DOMAINS = ["crossref.org", "api.openalex.org", "openalex.org", "pubmed.ncbi.nlm.nih.gov",
                   "europepmc.org", "doaj.org", "arxiv.org", "zenodo.org", "scielo.br"]


def browser_research_status() -> dict:
    try:
        import importlib.metadata as md
        version = md.version("browser-use")
        installed = True
    except md.PackageNotFoundError:
        version = None
        installed = False
    return {"provider":"browser-use","installed":installed,"version":version,
            "execution_enabled":False,"mode":"public_academic_read_only_policy",
            "allowed_domains":ALLOWED_DOMAINS,
            "blocked_actions":["login_or_authentication","form_submission","account_changes",
                                 "CAPTCHA_or_access_control_bypass","bulk_download","file_or_code_execution"],
            "note":"A política é uma camada de governança; o pacote browser-use não é instalado nem iniciado automaticamente."}
