> Language: **English** | [Portugues (BR)](./03-electron-js-and-web.pt-BR.md)

# Tutorial 03: Electron, JavaScript Bundles & WebAssembly

Modern desktop and web apps rarely ship unreadable machine code — they ship giant minified bundles, ASAR archives, and occasional WASM helpers. The biggest inference mistake is dumping an entire minified bundle into context.

## 1. Inventory Electron & ASAR Summary-First
1. Use `morluto/rea` (`open_binary` + `inspect_artifact` with `detail: "summary"`) to list files and hashes inside `app.asar`.
2. Inspect Electron fuses before attempting `--inspect` debugging. If `EnableNodeCliInspectArguments` is disabled, Electron ignores `--inspect`.
3. Extract only the modules relevant to your question rather than loading third-party `node_modules/`.

## 2. Unbundle and Deobfuscate Before Calling the LLM
- Run `j4k0xb/webcrack` to unpack Webpack/Browserify bundles and reverse `obfuscator.io` patterns.
- Run `pionxzh/wakaru` to unminify modern frontend builds and reverse Babel/TypeScript/SWC transforms.
- Use `relative/synchrony`, `HumanSecurity/restringer`, or `ben-sb/javascript-deobfuscator` when AST-level string decoding or control-flow flattening remains.

## 3. Handle Accompanying WebAssembly Modules
1. Identify `.wasm` modules (`0x00 0x61 0x73 0x6d` magic).
2. Convert to readable text/pseudocode with `WebAssembly/wabt` (`wasm2wat`, `wasm-decompile`, `wasm2c`).
3. Always analyze `.wasm` alongside its JavaScript glue file so imported/exported functions and memory layouts stay clear.

## 4. Verify Runtime Behavior and External API Origins
- Search extracted bundles for absolute API origins before running passive browser capture. Default capture scopes often match only the SPA page origin and silently drop API calls on separate subdomains.
- Use `vmoranv/jshookmcp` or CDP capture to verify real request/response payloads, or capture plaintext TLS via `gojue/ecapture`.
