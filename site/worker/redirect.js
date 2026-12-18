// The one piece of code that runs in front of the static site (2026-10-16). Every request
// passes through here first. If it arrived at an address other than thequietgalaxy.com
// (www, or the forwarding address whereareallthealiens.com), it is sent to the same page at
// thequietgalaxy.com with a permanent redirect. The workers.dev preview address is left
// alone so a preview can be looked at before the domain shows it. Everything else is
// served from the built site in dist/ as it is.
const CANONICAL = 'thequietgalaxy.com';

// Pages that moved to a new address, old path -> new path, each answered with a permanent
// redirect so links already shared keep working. The radio-search post moved on 2026-12-13,
// when the site switched to American spelling, and its share image moved with it. The
// year-end post for 2026 moved on 2026-12-17, the day it was published, when its title
// dropped the opening "Are we alone in the galaxy?", which the post of 2026-11-20 also uses.
const MOVED = {
  '/news/2026-12-11-three-radio-searches-for-other-civilisations-found-nothing/':
    '/news/2026-12-11-three-radio-searches-for-other-civilizations-found-nothing/',
  '/news/2026-12-11-three-radio-searches-for-other-civilisations-found-nothing-card.png':
    '/news/2026-12-11-three-radio-searches-for-other-civilizations-found-nothing-card.png',
  '/news/2026-12-17-are-we-alone-in-the-galaxy-what-the-search-for-alien-life-found-in-2026/':
    '/news/2026-12-17-what-the-search-for-alien-life-found-in-2026/',
  '/news/2026-12-17-are-we-alone-in-the-galaxy-what-the-search-for-alien-life-found-in-2026-card.png':
    '/news/2026-12-17-what-the-search-for-alien-life-found-in-2026-card.png',
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const host = url.hostname;
    const path = url.pathname.endsWith('.png') || url.pathname.endsWith('/') ? url.pathname : url.pathname + '/';
    if (MOVED[path]) {
      url.pathname = MOVED[path];
      if (!host.endsWith('.workers.dev') && host !== 'localhost') {
        url.hostname = CANONICAL;
        url.protocol = 'https:';
        url.port = '';
      }
      return Response.redirect(url.toString(), 301);
    }
    if (host !== CANONICAL && !host.endsWith('.workers.dev') && host !== 'localhost') {
      url.hostname = CANONICAL;
      url.protocol = 'https:';
      url.port = '';
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
