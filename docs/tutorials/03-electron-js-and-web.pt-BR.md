> Idioma: [English](./03-electron-js-and-web.md) | **Portugues (BR)**

# Tutorial 03: Electron, Bundles JavaScript e WebAssembly

Apps desktop e web modernos costumam distribuir bundles gigantes minificados, arquivos ASAR e modulos WASM. O maior erro de inferencia e jogar o bundle minificado inteiro no contexto.

## 1. Inventariar Electron e ASAR em Modo Summary-First
1. Use `morluto/rea` (`open_binary` + `inspect_artifact` com `detail: "summary"`) para listar arquivos e hashes dentro de `app.asar`.
2. Inspecione os Electron fuses antes de tentar `--inspect`. Se `EnableNodeCliInspectArguments` estiver desabilitado, o Electron ignora a flag.
3. Extraia apenas os modulos relevantes em vez de carregar todo `node_modules/`.

## 2. Desempacotar e Desofuscar Antes do LLM
- `j4k0xb/webcrack`: separa bundles Webpack/Browserify e reverte padroes de `obfuscator.io`.
- `pionxzh/wakaru`: desminifica builds modernos e reverte transpilacoes Babel/TypeScript/SWC.
- `relative/synchrony`, `HumanSecurity/restringer` ou `ben-sb/javascript-deobfuscator`: limpeza em nivel de AST.

## 3. Modulos WebAssembly (WASM)
1. Identifique arquivos `.wasm` (magic `0x00 0x61 0x73 0x6d`).
2. Converta com `WebAssembly/wabt` (`wasm2wat`, `wasm-decompile`, `wasm2c`).
3. Analise sempre junto do glue JS para manter visibilidade de imports, exports e memoria linear.

## 4. Verificar Trafego e Origens Reais de API
- Extraia URLs absolutas de API dos bundles antes da captura passiva: o escopo padrao costuma capturar apenas a origem da pagina e descartar chamadas para outros subdominios.
- Use `vmoranv/jshookmcp`, captura CDP ou `gojue/ecapture` para validar payloads reais.
