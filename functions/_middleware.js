export async function onRequest(context) {
  const url = new URL(context.request.url);

  // 1. Redirect permanent 301 de pe www.ponturivacante.ro -> ponturivacante.ro
  if (url.hostname === 'www.ponturivacante.ro') {
    url.hostname = 'ponturivacante.ro';
    url.protocol = 'https:';
    return Response.redirect(url.toString(), 301);
  }

  // 2. Server-side HTTP 302 instant pentru /go/hotel/ si /go/flight/
  // Elimina foaia goala si blocajele JS din browserele in-app (WhatsApp / Instagram / Facebook)
  const path = url.pathname.replace(/\/+$/, '');
  if (path === '/go/hotel' || path === '/go/flight') {
    const isFlight = path === '/go/flight';
    const rawTarget = url.searchParams.get('url');
    const provider = (url.searchParams.get('provider') || '').toLowerCase();

    if (!rawTarget || rawTarget === 'undefined' || !rawTarget.startsWith('http')) {
      return Response.redirect('https://ponturivacante.ro/', 302);
    }

    try {
      const target = new URL(rawTarget);
      const host = target.hostname.toLowerCase();

      if (isFlight) {
        if (host.includes('ryanair.com')) {
          target.searchParams.delete('tpAdults');
        }
        const isAirline =
          host.includes('wizzair.com') ||
          host.includes('ryanair.com') ||
          host.includes('austrian.com') ||
          host.includes('hisky.aero') ||
          host.includes('lufthansa.com') ||
          host.includes('flypgs.com') ||
          host.includes('tarom.ro');
        const isSearchEngine =
          host.includes('google.com') ||
          host.includes('skyscanner') ||
          host.includes('momondo');

        if (!isAirline && !isSearchEngine) {
          if (provider === 'kiwi' || host.includes('kiwi.com')) {
            target.searchParams.set('affilid', 'travelpayouts');
            target.searchParams.set('marker', '801687');
          } else if (provider === 'aviasales' || host.includes('aviasales.com')) {
            target.searchParams.set('marker', '801687');
          }
        }
      } else {
        if (host.includes('booking.com')) {
          if (!target.searchParams.get('aid')) {
            target.searchParams.set('aid', '304142');
          }
          // Curata simbolurile Unicode (ex: ★) din ss= care pot bloca Booking Mobile App
          const ss = target.searchParams.get('ss');
          if (ss) {
            const cleanSs = ss
              .replace(/[★☆•]/g, '')
              .replace(/[()]/g, ' ')
              .replace(/\s+/g, ' ')
              .trim();
            if (cleanSs) target.searchParams.set('ss', cleanSs);
          }
        } else if (provider === 'agoda' || host.includes('agoda.com')) {
          if (!target.searchParams.get('cid')) {
            target.searchParams.set('cid', '1980047');
          }
        }
      }

      return new Response(null, {
        status: 302,
        headers: {
          'Location': target.toString(),
          'Cache-Control': 'no-store, no-cache, must-revalidate',
          'X-Robots-Tag': 'noindex, nofollow'
        }
      });
    } catch (e) {
      return new Response(null, {
        status: 302,
        headers: {
          'Location': rawTarget,
          'Cache-Control': 'no-store',
          'X-Robots-Tag': 'noindex, nofollow'
        }
      });
    }
  }

  return context.next();
}
