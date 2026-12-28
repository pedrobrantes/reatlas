> Language: **English** | [Portugues (BR)](./05-protocols-tls-firmware.pt-BR.md)

# Tutorial 05: Protocols, Plaintext TLS & Multi-Binary Firmware

Opaque wire formats and embedded images defeat single-sample guesswork. Combine recursive unpacking, eBPF plaintext capture, multi-binary call tracing, and formal binary grammars.

## 1. Extract Firmware Recursively
1. Inspect and extract nested containers into a clean, isolated output directory using `onekey-sec/unblob` or `ReFirmLabs/binwalk` (v3).
2. Avoid assuming high-entropy regions are encrypted: compressed filesystems (SquashFS, LZMA, Zstd) share similar entropy profiles.
3. For UEFI volumes or ESP32 images, use `morluto/rea`'s dedicated inventory helpers before invoking a general disassembler.

## 2. Trace Cross-Library Dependencies
Embedded daemons split logic across custom shared libraries (`lib*.so`). Use `clearbluejar/pyghidra-mcp` to load interdependent binaries into a single headless Ghidra project so the agent traces callers across library boundaries.

## 3. Capture Plaintext Traffic and Decode Schemaless Payloads
- **TLS without CA pinning friction**: On supported Linux/Android kernels, capture plaintext SSL/TLS buffers directly with eBPF using `gojue/ecapture`.
- **Interactive HTTP/WebSocket debugging**: Use `mitmproxy/mitmproxy` or simulate upstream services in an isolated lab with `mandiant/flare-fakenet-ng`.
- **PCAP analysis**: Query recorded captures cleanly via `weirdmachine64/SharkMCP` (`sharkd`), `bx33661/Wireshark-MCP`, or `0xKoda/WireMCP`.
- **USB vendor protocols**: Capture and infer framing with evidence using `emirmrkaljevic/usb-rea`.
- **Opaque Protobuf**: Decode and inspect wire fields without `.proto` schemas using `nccgroup/blackboxprotobuf`.

## 4. Formalize and Validate the Schema
1. Compare at least three distinct inputs/captures before naming a field.
2. Encode the hypothesized wire format in a declarative `.ksy` file using `kaitai-io/kaitai_struct` (or model state machines with `netzob/netzob`).
3. Generate a deterministic parser and verify zero leftover bytes and consistent semantics across all samples.
