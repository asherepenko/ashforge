# typescript-native-lsp

Code intelligence for TypeScript and JavaScript in Claude Code, served by the language server built into TypeScript 7 (`tsc --lsp --stdio`).

TypeScript 7 is a native rewrite that no longer ships `tsserver.js`, so `typescript-language-server` cannot run against it. This plugin talks to the TypeScript 7 compiler directly instead.

## Requirements

TypeScript 7 or later on `PATH`:

```bash
bun add -g typescript   # or: npm install -g typescript
tsc --version           # Version 7.x
```

## Install

```
/plugin install typescript-native-lsp@ashforge
```

Disable `typescript-lsp@claude-plugins-official` if it is installed: both claim the same file extensions.

Claude Code only. Codex has no language server plugins, so this plugin ships no Codex manifest.
