// main.ts — news-image-20261203-v6 entry runner.
//
// Node 22, stdlib only. Runs draw.py to render the 1024x1024 news
// image, with a hard 10 second timeout (the v3 lesson: a 120 s draw
// timeout let a slow draw eat the whole 60 s scoring window and the
// submission was rejected). If draw.py times out, errors, or exits
// non-zero, fall back to the bundled entry.png shipped next to this
// file. Gate checks (PNG format, 1024x1024, <= 1 MiB) only warn.
// The process exits 1 only when there is no entry.png at all.
//
// Output: $MAKEFUN_OUTPUT_DIR/entry.png, or entry.png next to this
// script when MAKEFUN_OUTPUT_DIR is unset.

import { spawn } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  statSync,
} from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const DRAW_TIMEOUT_MS = 10_000;
const MAX_ENTRY_BYTES = 1_048_576; // 1 MiB
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR || SCRIPT_DIR;
const ENTRY = join(OUT_DIR, "entry.png");
const BUNDLED = join(SCRIPT_DIR, "entry.png");

function fallbackToBundled(): boolean {
  if (resolve(ENTRY) === resolve(BUNDLED)) {
    // Output dir is the script dir: the bundled file IS the output.
    return existsSync(ENTRY);
  }
  if (!existsSync(BUNDLED)) {
    console.error(`[main] fallback unavailable: no bundled ${BUNDLED}`);
    return false;
  }
  try {
    copyFileSync(BUNDLED, ENTRY);
    console.log(`[main] fallback: copied bundled entry.png to ${ENTRY}`);
    return true;
  } catch (err) {
    console.error(`[main] fallback copy failed: ${err}`);
    return false;
  }
}

// Gate checks: warn only, never exit. Returns true when entry.png
// exists and looks like a 1024x1024 PNG under 1 MiB.
function checkEntry(): boolean {
  if (!existsSync(ENTRY)) {
    console.error(`[main] gate: ${ENTRY} does not exist`);
    return false;
  }
  let ok = true;
  try {
    const size = statSync(ENTRY).size;
    if (size > MAX_ENTRY_BYTES) {
      console.error(
        `[main] gate warning: entry.png is ${size} bytes (> 1 MiB)`,
      );
      ok = false;
    }
    const head = readFileSync(ENTRY).subarray(0, 33);
    const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
    if (!head.subarray(0, 8).equals(pngSig)) {
      console.error("[main] gate warning: entry.png is not a PNG");
      ok = false;
    } else {
      const width = head.readUInt32BE(16);
      const height = head.readUInt32BE(20);
      if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
        console.error(
          `[main] gate warning: entry.png is ${width}x${height}, expected 1024x1024`,
        );
        ok = false;
      }
    }
  } catch (err) {
    console.error(`[main] gate check failed: ${err}`);
    ok = false;
  }
  return ok;
}

// Runs draw.py with a hard timeout. Resolves { ok, timedOut } — ok is
// true only when the child exits 0 before the deadline.
function runDraw(): Promise<{ ok: boolean; timedOut: boolean }> {
  return new Promise((resolvePromise) => {
    const child = spawn("python3", ["draw.py"], {
      cwd: SCRIPT_DIR,
      env: { ...process.env, MAKEFUN_OUTPUT_DIR: OUT_DIR },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let stderr = "";
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      console.error(
        `[main] draw.py exceeded ${DRAW_TIMEOUT_MS} ms; killing it`,
      );
      child.kill("SIGKILL");
    }, DRAW_TIMEOUT_MS);
    child.stderr.on("data", (chunk: Buffer) => {
      stderr += chunk.toString("utf8");
    });
    child.on("error", (err: Error) => {
      clearTimeout(timer);
      console.error(`[main] draw.py spawn failed: ${err}`);
      resolvePromise({ ok: false, timedOut });
    });
    child.on("close", (code: number | null) => {
      clearTimeout(timer);
      if (timedOut) {
        resolvePromise({ ok: false, timedOut: true });
      } else if (code !== 0) {
        console.error(`[main] draw.py exited with code ${code}`);
        if (stderr.trim()) {
          console.error(`[main] draw.py stderr: ${stderr.trim()}`);
        }
        resolvePromise({ ok: false, timedOut: false });
      } else {
        resolvePromise({ ok: true, timedOut: false });
      }
    });
  });
}

async function main(): Promise<void> {
  // v5 lesson: the output directory may not exist yet. Create it up
  // front; if creation fails, draw.py and the fallback copy would
  // both fail, so the final existence check below decides the exit.
  try {
    mkdirSync(OUT_DIR, { recursive: true });
  } catch (err) {
    console.error(`[main] could not create output dir ${OUT_DIR}: ${err}`);
  }

  const started = Date.now();
  const result = await runDraw();
  if (!result.ok) {
    console.error(
      `[main] draw.py ${result.timedOut ? "timed out" : "failed"}; ` +
        "falling back to bundled entry.png",
    );
    fallbackToBundled();
  }

  // Gate checks warn only; they never change the exit code.
  checkEntry();

  if (!existsSync(ENTRY)) {
    console.error("[main] no entry.png produced; exiting 1");
    process.exit(1);
  }
  const ms = Date.now() - started;
  const size = statSync(ENTRY).size;
  console.log(`[main] entry.png ready: ${ENTRY} (${size} bytes, ${ms} ms)`);
}

main().catch((err) => {
  // Unexpected failure: exit 1 only when there is still no entry.png.
  console.error(`[main] unexpected error: ${err}`);
  if (!existsSync(ENTRY)) {
    process.exit(1);
  }
});
