import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

// Decides whether a pushed tag may publish a release.
export function checkRelease({ tag, pluginJson, onMain }) {
  const fail = (error) => ({ ok: false, error });
  if (!/^v\d+\.\d+\.\d+$/.test(tag)) return fail(`Tag ${tag} is not of the form vMAJOR.MINOR.PATCH`);
  if (!onMain) return fail('Tagged commit is not on main');
  let plugin;
  try {
    plugin = JSON.parse(pluginJson);
  } catch {
    return fail('plugin.json is not valid JSON');
  }
  if (typeof plugin.version !== 'string') return fail('plugin.json has no version');
  if (tag !== `v${plugin.version}`) return fail(`Tag ${tag} does not match plugin version ${plugin.version}`);
  return { ok: true };
}

// Usage: ON_MAIN=true|false node release-check.mjs <tag> <path to plugin.json>
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [tag, path] = process.argv.slice(2);
  const result = checkRelease({ tag, pluginJson: readFileSync(path, 'utf8'), onMain: process.env.ON_MAIN === 'true' });
  if (!result.ok) {
    console.log(`::error::${result.error}`);
    process.exit(1);
  }
}
