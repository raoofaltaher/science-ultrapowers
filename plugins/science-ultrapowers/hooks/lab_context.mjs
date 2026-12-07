import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const pluginRoot = fileURLToPath(new URL('..', import.meta.url));
const primer = join(pluginRoot, 'skills', 'using-science-ultrapowers', 'SKILL.md');
const version = join(pluginRoot, '.codex-plugin', 'plugin.json');
const memorySkill = 'science-ultrapowers:remembering-for-the-lab';
const initSkill = 'science-ultrapowers:initializing-a-research-lab';

function nearestLab(cwd) {
  for (let directory = cwd; ; directory = dirname(directory)) {
    const lab = join(directory, 'research_lab');
    if (existsSync(join(lab, 'lab.json')) || existsSync(join(lab, 'memory', 'MEMORY.md'))) return lab;
    if (dirname(directory) === directory) return null;
  }
}

function jsonFile(path) {
  try {
    return JSON.parse(readFileSync(path, 'utf8'));
  } catch {
    return null;
  }
}

function memoryReminder(lab, cwd, compacted) {
  const disabled = ['SCIENCE_ULTRAPOWERS_NO_MEMORY_REMINDER', 'SCIENCE_ULTRAPOWERS_NO_MEMORY_NUDGE']
    .some((key) => !/^(|0|false|no|off)$/i.test(process.env[key] ?? ''));
  if (disabled || !lab || !existsSync(join(lab, 'memory', 'MEMORY.md'))) return '';
  const store = relative(cwd, join(lab, 'memory'));
  const context = compacted ? 'The conversation was shortened. ' : '';
  return `Lab memory reminder: ${context}Use ${memorySkill} for a checked fact worth carrying forward (${store}).`;
}

function labNotice(lab) {
  if (!lab) return '';
  const installed = jsonFile(version)?.version;
  const recorded = jsonFile(join(lab, 'lab.json'))?.pluginVersion;
  if (!installed || typeof recorded !== 'string' || installed === recorded) return '';
  if (recorded.length > 64 || !/^\d+\.\d+\.\d+(?:[-+][a-z0-9.\-]+)?$/i.test(recorded)) return '';
  return `The lab setup is from ${recorded}. Run ${initSkill} to review updates for ${installed}.`;
}

async function input() {
  let raw = '';
  process.stdin.setEncoding('utf8');
  for await (const chunk of process.stdin) raw += chunk;
  try {
    return JSON.parse(raw) ?? {};
  } catch {
    return {};
  }
}

async function main() {
  const event = await input();
  const name = event.hook_event_name;
  if (name !== 'SessionStart' && name !== 'UserPromptSubmit') return;
  const cwd = typeof event.cwd === 'string' ? resolve(event.cwd) : process.cwd();
  const lab = nearestLab(cwd);
  let context;
  if (name === 'UserPromptSubmit') {
    context = memoryReminder(lab, cwd, false);
  } else {
    if (event.source === 'fork') return;
    context = [
      `The installed science-ultrapowers plugin is at ${JSON.stringify(pluginRoot)}.`,
      readFileSync(primer, 'utf8').trimEnd(),
      labNotice(lab),
      event.source === 'compact' ? memoryReminder(lab, cwd, true) : '',
    ].filter(Boolean).join('\n\n');
  }
  if (context) {
    process.stdout.write(JSON.stringify({ hookSpecificOutput: { hookEventName: name, additionalContext: context } }) + '\n');
  }
}

process.stdout.on('error', (error) => {
  if (error.code !== 'EPIPE') throw error;
});
await main();
