# JARVIS 6.1 — instalação simplificada

## Windows 10/11: instalador gráfico

1. Extraia o pacote ZIP em uma pasta local.
2. Instale Python 3.11+ pelo site oficial, se ainda não estiver instalado.
3. Instale Inno Setup 6 (gratuito) e abra `installer/JARVIS-Setup.iss`.
4. Compile o script. O instalador gerado será `dist-installer/JARVIS-Setup-6.1.exe`.
5. Execute o EXE como usuário normal. Ele copia o projeto para `%LOCALAPPDATA%\Programs\JARVIS` e chama o preparador Python. Não requer administrador e não altera firewall/rede.
6. Use o atalho JARVIS para iniciar. A primeira instalação precisa de internet para baixar dependências Python.

O ambiente de desenvolvimento desta entrega não é Windows e não possui Inno Setup; portanto, o script `.iss` está incluído, mas o EXE precisa ser compilado no Windows com Inno Setup. O instalador requer Python 3.11+ instalado pelo usuário.

## Android: aplicativo nativo (projeto-fonte)

A pasta `android/JARVIS` é um projeto Android Studio/Kotlin. Abra essa pasta no Android Studio, aguarde a sincronização Gradle e use Build > Build Bundle(s) / APK(s) > Build APK(s). O APK de debug ficará em `app/build/outputs/apk/debug/`.

O app permite ler o QR Code temporário mostrado pelo JARVIS ou digitar o código. O token de sessão é armazenado com AndroidX EncryptedSharedPreferences/Android Keystore e usado para preencher a sessão WebView. O token não é colocado na URL nem em localStorage.

Para gerar o QR Code: no JARVIS Windows, conecte-se com o token mestre, abra Dispositivos e sincronização, informe o endereço que o Android realmente alcançará e escolha **Gerar QR Code para Android**. O QR expira em 10 minutos e só pode ser usado uma vez. O código de pareamento não substitui HTTPS em redes públicas.

Para rede local privada, o endereço HTTP deve ser um IP privado (ex.: `http://192.168.1.20:8765`) e ambos os aparelhos precisam estar na mesma rede. O firewall pode exigir uma regra manual restrita à rede privada. Não desative o firewall nem encaminhe portas no roteador. Para acesso fora da residência, configure VPN/HTTPS separadamente.

## Limitações conhecidas

- O projeto Android é código-fonte, não APK assinado/publicado. A compilação requer Android Studio, Android SDK e acesso aos repositórios Gradle.
- A tela do Android usa WebView para a interface web existente. Não é um cliente totalmente offline; a API depende do servidor JARVIS.
- O app permite HTTP apenas para endereços locais privados por validação da URL; ainda assim, em rede local HTTP não cifra o tráfego. Prefira HTTPS quando disponível.
- O QR de pareamento é uma credencial temporária: mostre-o apenas ao dispositivo que deseja autorizar.
- Nenhuma conta, hospedagem, assinatura ou cobrança é criada. Nenhuma regra de firewall, VPN ou roteador é modificada automaticamente.
