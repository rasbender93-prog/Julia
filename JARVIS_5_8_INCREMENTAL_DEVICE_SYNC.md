# JARVIS 5.8 — Incremental Device Sync

## Objetivo
Adicionar transporte incremental autenticado para dispositivos pareados, mantendo o modelo local-first e sem abrir portas, alterar firewall, configurar VPN ou aplicar conteúdo remoto automaticamente.

## Novos endpoints
- `GET /api/v4/device-session/status`
- `POST /api/v4/device-session/sync/push`
- `GET /api/v4/device-session/sync/pull?cursor=0&limit=100`

Use `Authorization: Bearer <session_token>` obtido no pareamento. O token de dispositivo é limitado a estes endpoints; endpoints administrativos continuam exigindo o token mestre.

## Semântica
- Push aceita até 100 eventos por lote; cada payload até 64 KiB.
- Tipos permitidos: `note`, `task`, `preference`.
- IDs de operação são idempotentes; repetição do mesmo evento não duplica registros.
- Reutilização do mesmo ID com conteúdo/origem divergente é reportada como conflito.
- Pull usa cursor monotônico e não ecoa eventos originados pelo próprio dispositivo.
- Dados recebidos são armazenados como eventos; não são aplicados automaticamente aos registros de negócio.
- Tokens revogados deixam de autorizar push/pull imediatamente.
- Credenciais são recusadas inclusive em objetos aninhados.

## Segurança e limites
O transporte deve ser publicado somente atrás de HTTPS e, preferencialmente, da VPN privada após implantação. Este incremento não configura TLS, VPN, firewall, DNS, NAT ou hospedagem. A proteção em trânsito depende do proxy/TLS do ambiente. Não se deve expor a API diretamente à internet.

O token de sessão é um segredo bearer: armazená-lo em cofre seguro do sistema operacional/cliente, nunca em URL, logs ou localStorage. A senha de criptografia de pacotes offline permanece separada da sessão.

## Implantação
Nenhuma alteração de rede ou serviço externo é feita por esta versão. A sincronização automática entre clientes requer ainda um cliente de sincronização com armazenamento seguro de tokens, TLS validado e revisão explícita de eventos antes de incorporá-los aos dados locais.
