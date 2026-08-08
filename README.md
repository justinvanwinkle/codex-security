# Codex Security

`@openai/codex-security` is a CLI and TypeScript SDK for finding, validating, and fixing security vulnerabilities in your code.

**See the [Codex Security Documentation](https://developers.openai.com/codex/security/cli)** for more details.

> Note: for best results, we recommend that your account is verified for [Trusted Access](https://chatgpt.com/cyber).

## Quick start

Requires Node.js 22 or later, Python 3.10 or later, and access to Codex Security.
If you use Python 3.10, also install `tomli`; the scan runtime rejects a 3.10
interpreter without it. Select another interpreter with `--python`, `pythonPath`,
or `PYTHON`.

Build the CLI from this checkout:

```bash
corepack enable
corepack prepare "$(node -p 'require("./sdk/typescript/package.json").packageManager')" --activate
pnpm --dir sdk/typescript install --frozen-lockfile
pnpm --dir sdk/typescript run build
```

Then run the CLI you just built:

```bash
node sdk/typescript/bin/codex-security.mjs login
node sdk/typescript/bin/codex-security.mjs scan .
node sdk/typescript/bin/codex-security.mjs scan . --model gpt-5.6-terra --effort high
```

To use the published release rather than this checkout, install it from npm:

```bash
npm install @openai/codex-security
npx @openai/codex-security scan .
```

For CI, set `OPENAI_API_KEY` or `CODEX_API_KEY` instead of signing in.

If both a ChatGPT sign-in and an API key are available, interactive scans ask
which credential to use. CI and other noninteractive scans keep the existing
API-key precedence. Select a credential explicitly when needed:

```bash
node sdk/typescript/bin/codex-security.mjs scan . --auth chatgpt
node sdk/typescript/bin/codex-security.mjs scan . --auth api-key
```

To make your ChatGPT sign-in the automatic default, unset any configured API
keys:

```bash
unset OPENAI_API_KEY CODEX_API_KEY
```

Scan history is stored in the Codex Security workbench database at
`$CODEX_HOME/state/plugins/codex-security/workbench.sqlite3`. If that directory
cannot be written, set `CODEX_SECURITY_STATE_DIR` to a writable directory
outside the repository.

## TypeScript SDK

Against this checkout, import the built entrypoint at
`sdk/typescript/dist/index.js`; the bare `@openai/codex-security` specifier
resolves to the npm release, not your local build.

```ts
import { CodexSecurity } from "@openai/codex-security";

const security = new CodexSecurity();

try {
  const result = await security.run(".");
  console.log(result.reportPath);
} finally {
  await security.close();
}
```

For installation, authentication, scan options, and CI setup, see the [official documentation](https://developers.openai.com/codex/security/cli).
