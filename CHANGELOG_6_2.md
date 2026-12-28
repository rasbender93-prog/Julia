# JARVIS 6.2 — QR Pairing, Android Keystore & Device Revocation

## Novidades
- Cliente Android Kotlin com leitura de QR Code via ZXing.
- QR `jarvis-pair-v1` validado e resgatado no endpoint de pareamento existente.
- Token de sessão armazenado cifrado com AES-GCM e chave não exportável do Android Keystore.
- Interface Android com conexão manual HTTPS, leitura de QR, identificação do dispositivo e revogação da própria sessão.
- Endpoint `DELETE /api/v4/device-session/self`, limitado à sessão autenticada que o invoca.
- A interface JavaScript nativa só aceita comandos enquanto a tela local de configuração está aberta; não expõe o token à página remota.
- Fluxos de build Windows/Android atualizados para 6.2.

## Limitações
- O APK/AAB e EXE precisam ser compilados no workflow ou nos ambientes nativos correspondentes.
- O QR de pareamento deve ser gerado na tela Dispositivos do servidor e exige HTTPS válido para o cliente Android.
- O cliente Android armazena a sessão, mas a sincronização em segundo plano e a integração do token nas telas de sincronização ainda são etapas futuras.
- Nenhuma porta, VPN, firewall, roteador ou serviço de hospedagem é alterado automaticamente.
