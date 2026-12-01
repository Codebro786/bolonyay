#!/usr/bin/env node
// PostToolUse hook (Write|Edit): block generic "AI slop" styling tokens in UI files.
// Reads the hook payload from stdin; exits 2 with a message on stderr when a banned
// token is found, so Claude rewrites the file. Cross-platform (Node only, no shell).
import { readFileSync, existsSync } from "node:fs";
import { extname, basename } from "node:path";

const CHECKED = new Set([".tsx", ".jsx", ".ts", ".js", ".css", ".html"]);
const BANNED = ["purple-", "indigo-", "violet-", "fuchsia-", "bg-clip-text"];

let payload = "";
process.stdin.on("data", (c) => (payload += c));
process.stdin.on("end", () => {
  let path = "";
  try {
    const data = JSON.parse(payload || "{}");
    path = data?.tool_input?.file_path || data?.tool_response?.filePath || "";
  } catch {
    process.exit(0);
  }
  if (!path || !CHECKED.has(extname(path).toLowerCase()) || !existsSync(path)) process.exit(0);
  if (/[\\/](node_modules|dist)[\\/]/.test(path)) process.exit(0);

  const lines = readFileSync(path, "utf8").split(/\r?\n/);
  const hits = [];
  lines.forEach((line, i) => {
    for (const token of BANNED) {
      if (line.toLowerCase().includes(token)) hits.push(`  line ${i + 1}: "${token}" in ${line.trim().slice(0, 100)}`);
    }
  });
  if (!hits.length) process.exit(0);
  process.stderr.write(
    `AI-slop guard: ${basename(path)} uses banned styling tokens (${BANNED.join(", ")}).\n` +
      hits.join("\n") +
      "\nRewrite these lines with the neutral palette and single accent defined in CLAUDE.md (no purple/indigo/violet/magenta, no gradient text).\n",
  );
  process.exit(2);
});
