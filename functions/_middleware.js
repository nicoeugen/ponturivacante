export async function onRequest(context) {
  const url = new URL(context.request.url);

  // Redirect permanent 301 de pe www.ponturivacante.ro -> ponturivacante.ro
  if (url.hostname === 'www.ponturivacante.ro') {
    url.hostname = 'ponturivacante.ro';
    url.protocol = 'https:';
    return Response.redirect(url.toString(), 301);
  }

  return context.next();
}
