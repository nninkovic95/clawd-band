import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

// Turns a release commit message into GitHub release notes.
export function releaseNotes(message) {
  const lines = message.split('\n').filter((line) => !/^Co-Authored-By:/i.test(line));
  lines[0] = lines[0].replace(/^Release \d+\.\d+\.\d+: (.)/, (_, first) => first.toUpperCase());
  return lines.join('\n').trim() + '\n';
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.stdout.write(releaseNotes(readFileSync(0, 'utf8')));
}
