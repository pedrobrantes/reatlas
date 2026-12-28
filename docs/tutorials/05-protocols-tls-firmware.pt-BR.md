> Idioma: [English](./05-protocols-tls-firmware.md) | **Portugues (BR)**

# Tutorial 05: Protocolos, TLS em Texto Claro e Firmware Multi-Binario

Protocolos binarios opacos e imagens embarcadas derrotam palpites baseados em uma unica amostra. Combine extracao recursiva, captura TLS via eBPF, rastreamento multi-binario e gramaticas formais.

## 1. Extrair Firmware Recursivamente
1. Desempacote containers aninhados em diretorio isolado com `onekey-sec/unblob` ou `ReFirmLabs/binwalk` (v3).
2. Nao assuma que alta entropia prova criptografia: filesystems comprimidos tem perfil semelhante.
3. Em volumes UEFI ou imagens ESP32, use os inspetores dedicados do `morluto/rea`.

## 2. Rastrear Chamadas Entre Bibliotecas
Daemons embarcados dividem logica entre multiplas `.so`. Use `clearbluejar/pyghidra-mcp` para analisar os binarios interdependentes no mesmo projeto Ghidra headless.

## 3. Capturar Trafego e Decodificar Payloads Sem Esquema
- **TLS sem dor de certificate pinning**: `gojue/ecapture` captura plaintext via eBPF em kernels Linux/Android compativeis.
- **Proxy interativo / simulacao**: `mitmproxy/mitmproxy` e `mandiant/flare-fakenet-ng` em laboratorio isolado.
- **PCAP**: Consultas estruturadas via `weirdmachine64/SharkMCP` (`sharkd`), `bx33661/Wireshark-MCP` ou `0xKoda/WireMCP`.
- **Protocolos USB**: `emirmrkaljevic/usb-rea` captura e infere frames com evidencias.
- **Protobuf sem `.proto`**: `nccgroup/blackboxprotobuf`.

## 4. Formalizar e Validar o Esquema
1. Compare pelo menos tres capturas/entradas distintas antes de nomear um campo.
2. Descreva o formato em `.ksy` com `kaitai-io/kaitai_struct` (ou modele estados com `netzob/netzob`).
3. Gere um parser deterministico e confirme ausencia de bytes sobrando em todas as amostras.
