import { defineConfig } from 'astro/config';
import rehypePageMarks from './src/lib/rehype-page-marks.mjs';

// charlespeguy.org — a digital archive of Péguy's Cahiers de la Quinzaine.
// Front door: the periodical. Péguy as gérant, foregrounded.
// Three reading axes (cahier / author / work); cahier is primary.
// See ~/.claude/projects/-Users-wilsonpruitt/memory/project_charlespeguy-site-direction.md

export default defineConfig({
  site: 'https://charlespeguy.org',
  markdown: { rehypePlugins: [rehypePageMarks] },
  build: {
    format: 'directory',
  },
});
