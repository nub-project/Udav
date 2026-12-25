import { readFileSync } from 'node:fs';

const udav = JSON.parse(readFileSync(new URL('./udav.tmLanguage.json', import.meta.url), 'utf8'));

export default {
  shiki: { langs: [{ ...udav, name: 'udav' }] },
};
