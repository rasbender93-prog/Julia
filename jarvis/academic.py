"""Estrutura de apoio acadêmico multidisciplinar; não atribui credenciais profissionais."""
DOMAINS = {
    "neurociencias": ["neuroanatomia funcional", "plasticidade sináptica", "aprendizagem motora", "atenção e memória", "neuroética"],
    "interface_cerebro_maquina": ["EEG e potenciais evocados", "BCI não invasiva", "decodificação de sinais", "usabilidade e acessibilidade", "privacidade neural"],
    "robotica": ["cinemática", "sensores e atuadores", "ROS 2 em simulador", "controle e segurança", "robótica assistiva"],
    "medicina": ["medicina baseada em evidências", "fisiologia", "prevenção", "segurança do paciente", "leitura crítica de estudos"],
    "filosofia": ["epistemologia", "ética da tecnologia", "filosofia da mente", "fenomenologia", "filosofia da ciência"],
    "biomecanica_esportiva": ["cinemática 2D/3D", "amplitude articular", "equilíbrio", "coordenação", "prevenção de lesões"]
}


def research_map() -> dict:
    return {
        "positioning": "Assistente de pesquisa e estudo; não é PhD, médico, treinador ou laboratório certificado.",
        "domains": DOMAINS,
        "workflow": ["formular pergunta", "definir escopo e população", "buscar literatura revisada por pares",
                     "avaliar desenho e risco de viés", "comparar resultados", "registrar incertezas",
                     "produzir síntese com referências e data de consulta"],
        "bci_safety": "Começar por literatura e conjuntos de dados públicos; não conectar eletrodos nem fazer experimentos humanos sem supervisão e aprovação ética.",
        "medical_safety": "Conteúdo educacional e pesquisa; não diagnostica nem substitui avaliação profissional.",
        "sports_scope": "Análise de postura e condicionamento não contactual; sem instruções de golpes, combate ou neutralização física."
    }
