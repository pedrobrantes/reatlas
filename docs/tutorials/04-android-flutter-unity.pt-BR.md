> Idioma: [English](./04-android-flutter-unity.md) | **Portugues (BR)**

# Tutorial 04: Android, Flutter, React Native e Unity IL2CPP

Apps mobile misturam bytecode gerenciado, snapshots AOT e bibliotecas nativas JNI. Sempre escolha a primeira ferramenta conforme o runtime real dentro do pacote.

## Passo 1: Identificar a Camada de Runtime
- `classes*.dex` + `AndroidManifest.xml` -> Android padrao (Java/Kotlin)
- `libflutter.so` + `libapp.so` -> Flutter (Dart AOT)
- `index.android.bundle` (`c6 1f bc 03`) -> React Native Hermes
- `libil2cpp.so` ou `GameAssembly.dll` + `global-metadata.dat` -> Unity IL2CPP
- `Info.plist` + Mach-O + `dyld_shared_cache` -> iOS / macOS

## Passo 2: Usar o Lifter Especifico do Runtime
- **Android DEX / Recursos**: Combine `1013503897/jadx-headless-mcp` (ou `zinja-coder/jadx-ai-mcp`) com `zinja-coder/apktool-mcp-server`. Abra bibliotecas `.so` no Ghidra via `bethington/ghidra-mcp` e conecte chamadas `RegisterNatives` / `Java_*`. Fluxos completos estao em `Fausto-404/ai-mobile-reverse-skills` e `index-login/MobileRE-Skill`.
- **Flutter**: `worawit/blutter` recupera pools de objetos Dart, nomes e disassembly anotado de `libapp.so`. Use `Impact-I/reFlutter` apenas em copias de teste autorizadas.
- **React Native Hermes**: Desmonte e descompile `.hbc` com `P1sec/hermes-dec`.
- **Unity IL2CPP**: Execute `Perfare/Il2CppDumper` ou `SamboyCoding/Cpp2IL` (ou `inspect_il2cpp_metadata` do `morluto/rea`) antes de abrir o binario nativo no Ghidra/IDA.
- **iOS / macOS**: Comece com `blacktop/ipsw` para inspecao Mach-O, metadados ObjC/Swift e `dyld_shared_cache`.

## Passo 3: Verificacao Dinamica
- Use `Gindhar2112/frida-mcp`, `sensepost/objection` ou `vfsfitvnm/frida-il2cpp-bridge` para observar argumentos e retornos reais.
- Quando houver certificate pinning (Flutter/BoringSSL), `gojue/ecapture` captura TLS em texto claro via eBPF sem precisar instalar CA customizada.
