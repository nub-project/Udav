import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://nub-project.github.io',
  base: '/Udav',
  integrations: [
    starlight({
      title: 'Udav',
      logo: { src: './src/assets/logo.svg' },
      favicon: '/favicon.svg',
      customCss: ['./src/styles/custom.css'],
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/nub-project/Udav' }],
      editLink: { baseUrl: 'https://github.com/nub-project/Udav/edit/main/website/' },
      defaultLocale: 'root',
      locales: {
        root: { label: 'Українська', lang: 'uk' },
        en: { label: 'English', lang: 'en' },
      },
      sidebar: [
        {
          label: 'Початок',
          translations: { en: 'Getting started' },
          items: [
            { slug: 'getting-started' },
            { slug: 'getting-started/installation' },
            { slug: 'getting-started/first-program' },
            { slug: 'getting-started/tutorial' },
            { slug: 'getting-started/command-line' },
          ],
        },
        {
          label: 'Мова',
          translations: { en: 'Language' },
          items: [
            { slug: 'language' },
            { slug: 'language/values-and-types' },
            { slug: 'language/operators' },
            { slug: 'language/strings' },
            { slug: 'language/control-flow' },
            { slug: 'language/functions' },
            { slug: 'language/collections' },
            { slug: 'language/classes' },
            { slug: 'language/modules' },
            { slug: 'language/exceptions' },
          ],
        },
        {
          label: 'Інструменти',
          translations: { en: 'Tools' },
          items: [
            { slug: 'tools/running' },
            { slug: 'tools/testing' },
            { slug: 'tools/format' },
            { slug: 'tools/convert' },
            { slug: 'tools/errors' },
            { slug: 'tools/editors' },
          ],
        },
        {
          label: 'Довідник',
          translations: { en: 'Reference' },
          items: [
            { slug: 'reference/keywords' },
            { slug: 'reference/differences' },
            { slug: 'reference/limitations' },
            { slug: 'reference/compatibility' },
          ],
        },
      ],
    }),
  ],
});
