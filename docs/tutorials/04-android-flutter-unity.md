> Language: **English** | [Portugues (BR)](./04-android-flutter-unity.pt-BR.md)

# Tutorial 04: Android, Flutter, React Native & Unity IL2CPP

Mobile apps split logic across managed bytecode, compiled AOT snapshots, and native JNI libraries. Always match your first-pass tool to the actual runtime inside the archive.

## Step 1: Identify the Runtime Layer
Open the APK/IPA/bundle inventory first:
- `classes*.dex` + `AndroidManifest.xml` -> Standard Android (Java/Kotlin)
- `libflutter.so` + `libapp.so` -> Flutter (Dart AOT snapshot)
- `index.android.bundle` with Hermes header (`c6 1f bc 03`) -> React Native Hermes
- `libil2cpp.so` or `GameAssembly.dll` + `global-metadata.dat` -> Unity IL2CPP
- `Info.plist` + Mach-O + `dyld_shared_cache` -> iOS / macOS

## Step 2: Run the Runtime-Specific Lifter
- **Android DEX / Resources**: Pair `1013503897/jadx-headless-mcp` (or `zinja-coder/jadx-ai-mcp`) with `zinja-coder/apktool-mcp-server`. For native JNI libraries inside `lib/<abi>/*.so`, open them in Ghidra via `bethington/ghidra-mcp` and cross-link `RegisterNatives` / exported `Java_*` symbols. Orchestration patterns live in `Fausto-404/ai-mobile-reverse-skills` and `index-login/MobileRE-Skill`.
- **Flutter**: Use `worawit/blutter` to recover Dart object pools, function names, and annotated disassembly from `libapp.so`. Use `Impact-I/reFlutter` only when patching an authorized test copy for snapshot/traffic visibility.
- **React Native Hermes**: Disassemble and decompile `.hbc` bundles with `P1sec/hermes-dec`.
- **Unity IL2CPP**: Run `Perfare/Il2CppDumper` or `SamboyCoding/Cpp2IL` (or `morluto/rea`'s `inspect_il2cpp_metadata`) before loading the native binary into Ghidra or IDA.
- **iOS / macOS**: Start with `blacktop/ipsw` for Mach-O inspection, Objective-C/Swift metadata, and `dyld_shared_cache` extraction.

## Step 3: Verify Dynamically
- Use `Gindhar2112/frida-mcp`, `sensepost/objection`, or `vfsfitvnm/frida-il2cpp-bridge` to log actual decrypted arguments, keys, and return values.
- Remember that certificate pinning inside Flutter/BoringSSL or native apps blocks normal system CA proxies; `gojue/ecapture` captures TLS plaintext via eBPF on supported Linux/Android kernels without installing a custom CA.
