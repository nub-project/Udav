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
          items: [{ slug: 'start/install' }, { slug: 'start/usage' }],
        },
        {
          label: 'Посібник',
          translations: { en: 'Guide' },
          items: [{ slug: 'guide/how-it-works' }, { slug: 'guide/syntax' }, { slug: 'guide/examples' }],
        },
        {
          label: 'Інструменти',
          translations: { en: 'Tools' },
          items: [{ slug: 'tools/errors' }, { slug: 'tools/testing' }, { slug: 'tools/format' }, { slug: 'tools/convert' }],
        },
        {
          label: 'Довідник',
          translations: { en: 'Reference' },
          items: [{ slug: 'reference/keywords' }, { slug: 'reference/limitations' }],
        },
      ],
    }),
  ],
});
