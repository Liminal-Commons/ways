// Built by tools/plugin/build_plugin.py; never edit this file by hand.
// Puts the time in the system prompt before each model call, from bin/ways-hook three folders up from this file in
// the ways' clone. The hook's name is unconfirmed on opencode 1.19.6 (report D).
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const hook = fileURLToPath(new URL("../../../bin/ways-hook", import.meta.url));

function theTime() {
  const args = ["run", "--no-project", "python", "-X", "utf8", "-I", hook, "opencode", "prompt"];
  return execFileSync("uv", args, { encoding: "utf8" });
}

export const Ways = async () => ({
  "experimental.chat.system.transform": async (_input, output) => {
    output.system.push(theTime());
  },
});
