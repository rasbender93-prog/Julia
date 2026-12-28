# JARVIS 6.2 — Pareamento Android por QR

1. Inicie o servidor JARVIS em ambiente com HTTPS válido.
2. Abra a seção **Dispositivos e sincronização incremental** no painel web.
3. Informe a URL HTTPS que o Android alcançará e gere o QR temporário.
4. No Android, instale o APK de build confiável, abra JARVIS e toque em **Ler QR Code de pareamento**.
5. O cliente verifica o formato do QR, exige HTTPS, envia o código de uso único ao endpoint `/api/v4/devices/pair` e guarda o token cifrado com chave Android Keystore.
6. Para revogar, abra a tela de configuração do cliente e use **Desconectar e revogar este dispositivo**. A revogação é enviada ao endpoint `DELETE /api/v4/device-session/self`.

O token não é exposto ao JavaScript da página remota. O QR expira e é de uso único. Use apenas servidor próprio/autorizado e mantenha o HTTPS com certificado válido.
