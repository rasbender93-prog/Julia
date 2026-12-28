# Relatório de validação — JARVIS 7.48

## Testes automatizados
- `pytest -q`: **389 passed, 2 warnings**.
- Os dois avisos são warnings já existentes do Biopython em fixtures demonstrativas do módulo de bioinformática.
- Seis novos testes verificam catálogo de plugins, aprovação de efeitos colaterais, fronteira ChatGPT/runtime local, contrato de adaptador, bloqueio de operações não permitidas e filtro por domínio.

## Plugins
O catálogo inclui OpenArt, GitHub, Notion, Canva, TinyFish, AI App Modelune e DataCamp. Isso não significa que esses serviços estejam automaticamente ligados ao runtime local do JARVIS. O bridge não envia chamadas: ele classifica capacidades e exige aprovação/contrato antes de qualquer integração real.

A busca no GitHub conectado não encontrou repositório instalado com o nome JARVIS Julia Adaptive Engineering. Portanto, a versão foi mantida como pacote local, sem publicar ou alterar repositório remoto.

## Limitações não resolvidas
- Blender não está instalado neste ambiente: rig facial e exportação/reimportação GLB continuam pendentes.
- Gradle/Android SDK não estão disponíveis: APK e sincronização física bidirecional continuam pendentes.
- Pesos SentenceTransformer locais não foram fornecidos; fallback local permanece disponível.
- Nenhum serviço pago, API key ou hospedagem foi adicionado.
