export const environment = {
  production: true,
  // Same-origin: nginx proxies /api/* to the backend container. Cross-origin
  // to a private LAN IP would only work for browsers on the LAN, breaking
  // the site for anyone reaching it through file.sparktobloom.com.
  apiUrl: ''
};
